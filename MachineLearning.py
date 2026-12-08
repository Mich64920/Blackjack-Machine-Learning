import pandas as pd
import ast
import os
import time
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
import gc
# pyright: ignore[reportMissingImports]
from datetime import datetime
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, LSTM, Dense, Conv1D, Flatten, Concatenate, Masking, Dropout
from tensorflow.keras.activations import swish
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.layers import BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.models import load_model
from tensorflow.keras.mixed_precision import LossScaleOptimizer
from keras.preprocessing.sequence import pad_sequences

if tf.config.list_physical_devices('GPU'):
    tf.keras.mixed_precision.set_global_policy('mixed_float16')
    print("GPU detected, accelerated training.")
else:
    tf.keras.mixed_precision.set_global_policy("float32")
    print("No GPU found, training is slower.")

os.environ["OMP_NUM_THREADS"] = "16"
os.environ["TF_NUM_INTRAOP_THREADS"] = "16"
os.environ["TF_NUM_INTEROP_THREADS"] = "16"

tf.config.threading.set_intra_op_parallelism_threads(16)
tf.config.threading.set_inter_op_parallelism_threads(16)

BASE_DIR = os.getcwd()
CONFIG = {"model_path": os.path.join(BASE_DIR, "blackjackML.keras"), "simulation_folder": os.path.join(BASE_DIR, "blackjack_simulation"),"log_file": os.path.join(BASE_DIR, "training_log.csv"), "check_interval": 60,"max_length": 20,"epochs_per_file": 1,"BATCH_SIZE": 2048,"LEARNING_RATE": 1e-5}
os.makedirs(CONFIG["simulation_folder"], exist_ok=True)

print("BASE_DIR:", BASE_DIR)
print("Simulation folder exists:", os.path.exists(CONFIG["simulation_folder"]))
print("Model path:", CONFIG["model_path"])

CONFIG["idle_timout_sec"] = 300

base_opt = Adam(learning_rate = CONFIG["LEARNING_RATE"])
opt = LossScaleOptimizer(base_opt)

rank_map = {'A':1, 'J':11, 'Q':12,'K':13}
suit_map = {'clubs':0,'diamonds':1,'hearts':2,'spades':3}
action_map = {"hit": 0, "stand": 1, "double": 2, "split": 3, "surrender": 4}
number_classes = 5

def card_to_vector(card):
    rank, suit = card.split(" of ")
    
    if rank in rank_map:
        rank_val = rank_map[rank]
    else:
        rank_val = int(rank)
    return [rank_val, suit_map[suit]]

def hand_to_sequence(hand_str):
    cards = ast.literal_eval(hand_str)
    return [card_to_vector(card) for card in cards]

def load(csv_path):
    df = pd.read_csv(csv_path, dtype={"Player Hand": str, "Dealer": str, "Actions": str, "Blackjack": str}, low_memory = False)
    required_columns = ["Player Hand", "Dealer", "Actions", "Blackjack"]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"CSV file{csv_path} missing required column: {col}")
    df["Player_Code"] = df["Player Hand"].apply(hand_to_sequence)
    df["Dealer_Code"] = df["Dealer"].apply(hand_to_sequence)
    df["Combined"] = df["Player_Code"] + df["Dealer_Code"]
    df = df[df["Blackjack"].astype(str).str.lower() != "true"]
    df["FinalAction"] = df["Actions"].astype(str).apply(lambda x: x.split(";")[-1].strip().lower())
    df = df[df["FinalAction"].str.lower() != "Dealer Blackjack"]
    
    df["Label"] = df["FinalAction"].map(action_map)
    df = df[~df["Label"].isna()]
    df = df.sample(frac=1).reset_index(drop=True)

    X = pad_sequences(df["Combined"], maxlen= CONFIG["max_length"], padding='post', value = -1.0)
    y = df["Label"].astype(int).values

    return X,y

def log_training(file_name, loss, acc, val_loss = None, val_acc = None):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_row = pd.DataFrame([{"timestamp": now, "file": file_name, "train_loss": round(float(loss),6), "train_accuracy": round(float(acc),6)}])
    if not os.path.exists(CONFIG["log_file"]):
        new_row.to_csv(CONFIG["log_file"], index=False)
    else:
        new_row.to_csv(CONFIG["log_file"],mode='a',index=False, header=False)

def plot_progress():
    if not os.path.exists(CONFIG["log_file"]):
        print("No training log found")
        return
    df = pd.read_csv(CONFIG["log_file"])
    if len(df) > 5:
        plt.figure(figsize=(8,4))
        plt.plot(df["train_accuracy"], label = "Train Accuracy", color = 'blue')
        plt.plot(df["val_acc"], label = "Validation Accuracy", color = 'orange')
        plt.title("Training Over Time")
        plt.xlabel("Training Sessions")
        plt.ylabel("Accuracy")
        plt.legend()
        plt.grid(True)
        plt.show()

def build_model(input_shape, num_classes):
    input_layer = Input(shape=input_shape)

    x_rnn = Masking(mask_value=-1.0)(input_layer)
    x_rnn = LSTM(256, return_sequences=True)(x_rnn)
    x_rnn = BatchNormalization()(x_rnn)
    x_rnn = LSTM(128, return_sequences=True)(x_rnn)
    x_rnn = BatchNormalization()(x_rnn)
    x_rnn = LSTM(64)(x_rnn)

    x_cnn = input_layer
    x_cnn = Conv1D(filters=64,kernel_size=3,activation=swish)(x_cnn)
    x_cnn = Conv1D(filters=32,kernel_size=3,activation=swish)(x_cnn)
    x_cnn = Conv1D(filters=16,kernel_size=3,activation=swish)(x_cnn)
    x_cnn = Flatten()(x_cnn)

    x_dnn = Flatten()(input_layer)
    x_dnn = Dense(256,activation=swish)(x_dnn)
    x_dnn = Dropout(0.1)(x_dnn)
    x_dnn = Dense(128,activation=swish)(x_dnn)
    x_dnn = Dropout(0.1)(x_dnn)
    x_dnn = Dense(64,activation=swish)(x_dnn)
    x_dnn = Dropout(0.1)(x_dnn)
    x_dnn = Dense(32,activation=swish)(x_dnn)
    x_dnn = Dropout(0.1)(x_dnn)
    x_dnn = Dense(16,activation=swish)(x_dnn)
    x_dnn = Dropout(0.1)(x_dnn)
    x_dnn = Dense(8,activation=swish)(x_dnn)
    x_dnn = Dropout(0.1)(x_dnn)
    x_dnn = Dense(4,activation=swish)(x_dnn)

    x = Concatenate()([x_rnn,x_cnn,x_dnn])
    x=Dense(256, activation='swish')(x)
    x = Dropout(0.2)(x)
    x =Dense(128, activation='swish')(x)
    x = Dropout(0.2)(x)
    x=Dense(64, activation='swish')(x)
    x = Dropout(0.2)(x)
    x=Dense(32, activation='swish')(x)
    x  = Dropout(0.2)(x)
    x=Dense(16, activation='swish')(x)
    output = Dense(number_classes, activation = 'softmax')(x)

    model = Model(inputs=input_layer,outputs=output)
    model.compile(optimizer =opt, loss ='sparse_categorical_crossentropy', metrics=['accuracy'])
    return model

def get_build_model(sample_X, sample_y):
    model = None
    
    if os.path.exists(CONFIG["model_path"]):
        try:
            model = load_model(CONFIG["model_path"], compile = True)
            print("Loaded existing model")
        except Exception as e:
            print("Failed to load existing model")
            print(e)
    if model is None:
        print("Building new model")
        model = build_model(input_shape=(sample_X.shape[1], sample_X.shape[2]), num_classes = len(np.unique(sample_y)))
        model.save(CONFIG["model_path"])
        print("New model saved")
    return model

def continuous_train():
    print("\n Staring continous training")
    csv_files = [f for f in os.listdir(CONFIG["simulation_folder"]) if f.endswith(".csv")]
    if not csv_files:
        print("No CSV files found, waiting")
        time.sleep(CONFIG["check_interval"])
        return
    sample_X, sample_y = load(os.path.join(CONFIG["simulation_folder"], csv_files[0]))
    model = get_build_model(sample_X, sample_y)
    processed_files = set()
    idle_start = time.time()

    while True:
        csv_files = [f for f in os.listdir(CONFIG["simulation_folder"]) if f.endswith(".csv")]
        new_files = [f for f in csv_files if f not in processed_files]

        if new_files:
           idle_start = time.time()
           for f in new_files:
               print(f"\n Training on {f}")
               X,y = load(os.path.join(CONFIG["simulation_folder"],f))
               history = model.fit(X,y, epochs = CONFIG["epochs_per_file"], batch_size = CONFIG["BATCH_SIZE"], verbose = 1, callbacks=callbacks)
               loss = history.history['loss'][-1]
               acc = history.history['accuracy'][-1]
               log_training(f,loss,acc)
               print(f"Logged {f}| Loss:{loss:.4f} | Acc: {acc:.4f} ")
               model.save(CONFIG["model_path"])
               plot_progress()
               processed_files.add(f)
        else:
            idle_elapsed = time.time() - idle_start
            remaining = CONFIG["idle_timout_sec"] - idle_elapsed
            if remaining <= 0:
                print("No new files for 5 minutes, stopping")
                break
            print("No new files, waiting")
            time.sleep(CONFIG["check_interval"])

if __name__ == "__main__":
    continuous_train()
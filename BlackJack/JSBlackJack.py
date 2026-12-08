from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask import render_template
from logic import Shoe, FirstCut, Shuffler, Randomizer, final, card_values, side_bets
import random
import os

app = Flask(__name__, static_url_path='/static', static_folder="static", template_folder="templates")
CORS(app)

class Game:
    def __init__(self):
        self.deck = card_values.reshuffle()
        self.players= []
        self.dealer = []
        self.round = 1
        self.penetration = random.uniform(0.1,0.9)
        self.max_splits = 4
    
    def start_game(self, number_players):
        self.players = [{"name": f"Player {i+1}", "hand": [], "bets": [], "actions": {}, "balance": 1000, "bet":0, "split_count":0, "insurance": False, "21+3_bet": 0, "perfect_pair_bet":0} for i in range(number_players)]
        self.dealer =[]
        self.deck = card_values.reshuffle()
        self.round = 1
        return self.players
    
    def bet(self, name, amount):
        for player in self.players:
            if player["name"] == name:
                if player["balance"] >= amount:
                    player["balance"] -= amount
                    player["bets"].append(amount)
                    player["bet"] = amount
                    return {"status": "success", "balance": player["balance"]}
                else:
                    return {"status": "error", "message": "Insufficient funds"}
        return {"status": "error", "message": "Player not found"}
    
    def side_bet(self,name,bet_type,amount):
        for p in self.players:
            if p["name"] == name:
                if 5 <= amount <= min(25,p['balance']):
                    if bet_type == "21+3": 
                        p['21+3_bet'] = amount
                    elif bet_type == "perfect_pair":
                        p['perfect_pair_bet'] = amount
                    else:
                        return {"bet_action": False, "message": "Invalid side bet"}
                    p["balance"] -= amount
                    return {"bet_action": True}
        return {"bet_action": False}

    def deal(self):
        for player in self.players:
            player["hand"] = [self.deck.pop(), self.deck.pop()]
            player["hands"] = [player["hand"]]
        self.dealer = [self.deck.pop(), self.deck.pop()]
        return {"dealer": [self.dealer[0], "Hidden"], "players":[{"name": p["name"], "hand": p["hand"]} for p in self.players]}
    
    def insurance(self,name):
        if not self.dealer or not self.dealer[0].startswith("A"):
            return{"success": False, "message": "No dealer Ace"}
        for p in self.players:
            if p["name"] == name:
                insurance_bet = p["bet"] //2
                if p["balance"] >= insurance_bet:
                    p["balance"] -= insurance_bet
                    if card_values.calc_score(self.dealer) == 21:
                        p["balance"] += insurance_bet *3
                        p["insurance"] = True
                        return{"success": True, "won": True}
                    return {"success": True, "won": False}
        return{"success": False}
    
    def bj_check(self):
        results =[]
        dealer_blackjack = card_values.calc_score(self.dealer) == 21 and len(self.dealer) == 2
        for p in self.players:
            player_blackjack = card_values.calc_score(p["hand"]) == 21 and len(p["hand"]) == 2
            if player_blackjack:
                if dealer_blackjack:
                    p["balance"] += p["bet"]
                    result = "push"
                else:
                    p["balance"] +=int(p["bet"]*2.5)
                    result = "blackjack"
                p["bet"] = 0
            else:
                result = "no_blackjack"
            results.append({"name": p["name"], "result": result})
        return results
    
    def hit(self, name, hand_index =0):
        for p in self.players:
            if p["name"] == name:
                hands = p.get("hands", [])
                hand = hands[hand_index] if hands else p["hand"]
                hand.append(self.deck.pop())
                return {"hand": hand, "score": card_values.calc_score(hand)}
    
    def surrender(self,name):
        for p in self.players:
            if p["name"] == name and p["bet"] >0:
                surrender_amount = p["bet"] //2
                p["balance"] += surrender_amount
                p["bet"] = 0
                return {"success": True, "surrender": surrender_amount}
        return{"success": False}
    
    def double(self, name):
        for p in self.players:
            if p["name"] != name:
                continue
            p.setdefault("hands", [])
            p.setdefault("bets", [])
                
            if p["hands"]:
                if len(p["bets"]) >0 and p["balance"] >= p["bets"][0]:
                    p["balance"] -= p["bets"][0]
                    p["actions"][0] = "double"
                    p["hands"][0].append(self.deck.pop())
                    return {"hand": p["hands"][0],"score": card_values.calc_score(p["hands"][0]),"bet_action": "double down (split hand)"}
                else:
                    return{"error": "Not enough balance or missing hand"}
            if p["balance"] >= p["bet"]:
                p["balance"] -= p["bet"]
                p["bet"] *= 2
                p["hand"].append(self.deck.pop())
                return {"hand": p["hand"],"score": card_values.calc_score(p["hand"]),"bet_action": "double down"}
        return {"error": "Not enough balance"}

    def split_hand(self, name):
        for p in self.players:
            if p["name"] == name:
                if "hand" not in p or len(p["hand"]) !=2:
                    return{"success": False, "message": "Invalid hand for splitting"}

                if p["hand"][0].split()[0] == p["hand"][1].split()[0]:
                    if p["balance"] >= p["bet"] and p["split_count"] < self.max_splits:
                        p["split_count"] += 1
                        original_bet = p["bet"]
                        p["balance"] -= original_bet
                        hand1 = [p["hand"][0], self.deck.pop()]
                        hand2 = [p["hand"][1], self.deck.pop()]
                        p.setdefault("hands",[])
                        p.setdefault("bets",[])
                        p.setdefault("actions",{})
                        p["hands"] = [hand1, hand2]  
                        p["bets"] = [original_bet, original_bet]
                        p["actions"] = {i: None for i in range(len(p["hands"]))}  
                        p["hand"] = []
                        return {"success": True,"message": f"{p['name']} split into 2 hands.","hands": [{"index":0, "cards":hand1}, {"index":1, "cards":hand2}],"balance": p["balance"]}
        return {"success": False, "message": "Player not found"}

    def player_action(self, name, hand_index, action):
        for p in self.players:
            if p["name"] == name:
                    p.setdefault("hands", [])
                    p.setdefault("bets", [])
                    p.setdefault("actions", {})
                    
                    hands = p["hands"] if p["hands"] else [p["hand"]]
                    bets = p["bets"] if p["bets"] else [p["bet"] for _ in hands]
            
                    if hand_index < 0 or hand_index >= len(hands):
                        return{"error": "Invalid hand index"}
                    
                    hand = hands[hand_index]
                    bet = bets[hand_index]
            
            if p["actions"].get(hand_index) == "stand":
                return {"error": "This hand stood"}

            if action == "hit":
                hand.append(self.deck.pop())
                return {"hand": hand, "score": card_values.calc_score(hand)}

            elif action == "stand":
                p.setdefault("actions", {})[hand_index] = "stand"
                return {"status": "stand", "hand": hand, "score": card_values.calc_score(hand)}

            elif action == "double":
                if p["balance"] >= bet:
                    p["balance"] -= bet
                    p["bets"][hand_index] *= 2
                    hand.append(self.deck.pop())
                    return {"status": "double", "hand": hand, "score": card_values.calc_score(hand)}
                else:
                    return {"error": "Not enough balance to double"}

            elif action == "split":
                if len(hand) != 2 or hand[0].split()[0] != hand[1].split()[0]:
                    return {"error": "Cannot split this hand"}
                if p["split_count"] >= self.max_splits:
                    return {"error": "Max splits reached"}
                if p["balance"] < bet:
                    return {"error": "Not enough balance to split"}
                p["split_count"] += 1
                new_hand1 = [hand[0], self.deck.pop()]
                new_hand2 = [hand[1], self.deck.pop()]
                p["balance"] -= bet
                hands[hand_index] = new_hand1
                hands.insert(hand_index + 1, new_hand2)
                bets.insert(hand_index + 1, bet)
                p["actions"][hand_index] = None
                p["actions"][hand_index + 1] = None
                return {"status": "resplit", "hands": hands}
        return {"error": "Player not found"}

    def dealer_turn(self):
        while card_values.calc_score(self.dealer) <17:
            self.dealer.append(self.deck.pop())
        return {"dealer": self.dealer, "score": card_values.calc_score(self.dealer)}
    
    def reset(self):
        self.deck = card_values.reshuffle()
        self.dealer = []
        for p in self.players:
            p["hand"] = []
            p["hands"] = []
            p["bets"] = []
            p["actions"] = {}
            p["split_count"] = 0
            p["bet"] = 0
            p["21+3_bet"] = 0
            p["perfect_pair_bet"] = 0
            p["insurance"] = False

    def round_eval(self):
        dealer_score = card_values.calc_score(self.dealer)
        results = []

        for p in self.players:
            hands = p.get("hands", [p["hand"]])
            bets = p.get("bets",[p["bet"]])

            for i, hand in enumerate(hands):
                player_score = card_values.calc_score(hand)
                bet = bets[i]
                outcome ="lose"
            
                if player_score >21:
                    outcome = "bust"
                elif dealer_score > 21 or player_score > dealer_score:
                    p["balance"] += bet*2
                    outcome ="win"
                elif player_score == dealer_score:
                    p["balance"] += bet
                    outcome = "push"
                bets[i] = 0
                results.append({"name": p["name"], "hand_index": i, "hand": hand, "player_score": player_score, "dealer_score": dealer_score, "outcome": outcome, "balance": p["balance"]})
        summary = [{"name": p["name"], "balance": p["balance"]} for p in self.players]
        self.round += 1
        self.reset()
        return{"results": results, "summary": summary}

    def sidebet_eval(self):
        results = []
        for p in self.players:
            if p["21+3_bet"] >0:
                payout = side_bets.twenty_one_plus_three(p["hand"], self.dealer[0])
                if payout >0:
                    win = payout * p["21+3_bet"]
                    p["balance"] += win
                    results.append({"name":p["name"], "side_bet": "21+3", "payout": payout, "win": win})
            if p["perfect_pair_bet"] >0:
                payout = side_bets.perfect_pairs(p["hand"])
                if payout > 0:
                    win = payout *p["perfect_pair_bet"]
                    p["balance"] += win
                    results.append({"name":p["name"], "side_bet": "perfect_pair", "payout": payout, "win": win})
        return results

    def penetration_checker(self):
        starting_deck = 312
        if len(self.deck) < int(starting_deck * (1-self.penetration)):
            self.deck = card_values.reshuffle()
            self.penetration = random.uniform(0.1,0.9)
            return {"reshuffled": True, "penetration": round(self.penetration, 2)}
        return {"reshuffled": False, "cards_left": len(self.deck)}
    
    @staticmethod
    def format_card(card):
        value, suit = card.split(' of ')
        suit_initial = {"spades": "S", "hearts": "H", "diamonds": "D", "clubs": "C"}
        return value[0].upper() + suit_initial[suit]
    
game = Game()

@app.route('/start', methods=['POST'])
def start():
    data = request.get_json()
    number_players = data.get("players", 1)
    name = data.get("name", "Player 1")
    balance = data.get("balance", 1000)
    game.start_game(number_players)
    for p in game.players:
        if p["name"] == name:
            p["balance"] = balance
            break
    return jsonify({"message": "Game started", "players": game.players})


@app.route("/bet", methods=["POST"])
def place_bet():
    data=request.json
    if "name" not in data or "amount" not in data:
        return jsonify({"status": "error", "message": "Missing required fields"}), 400
    return jsonify(game.bet(data["name"], data["amount"]))

@app.route('/sidebet', methods=['POST'])
def side_bet():
    data = request.json
    name = data.get("name")
    bet_type = data.get("type")
    amount = data.get("amount")
    return jsonify(game.side_bet(name, bet_type, amount))

@app.route("/deal", methods =["POST"])
def deal():
    reshuffle_info = game.penetration_checker()
    result = game.deal()
    result.update(reshuffle_info)
    return jsonify(result)

@app.route("/insurance", methods=["POST"])
def insurance():
    data = request.json
    return jsonify(game.insurance(data["name"]))

@app.route("/bj_check", methods=["GET"])
def bj_check():
    return jsonify(game.bj_check())

@app.route("/hit", methods=["POST"])
def hit():
    data = request.json
    return jsonify(game.hit(data["name"]))

@app.route("/surrender", methods=["POST"])
def surrender():
    data = request.json
    return jsonify(game.surrender(data["name"]))

@app.route("/double", methods=["POST"])
def double():
    data = request.json
    return jsonify(game.double(data["name"]))

@app.route("/split", methods=["POST"])
def split():
    data = request.json
    return jsonify(game.split_hand(data["name"]))

@app.route("/player_action", methods=["POST"])
def action():
    data = request.json
    return jsonify(game.player_action(data["name"], data["hand_index"], data["action"]))

@app.route("/dealer_turn", methods=["GET"])
def dealer():
    return jsonify(game.dealer_turn())

@app.route("/state", methods = ["GET"])
def state():
    return jsonify({"players":[{"name": p["name"],"balance": p["balance"], "hands":p.get("hands",p["hand"]),"bets": p.get("bets",[p["bet"]]), "split_count":p.get("split_count", 0)} for p in game.players],"dealer":game.dealer,"round":game.round,"deck_size":len(game.deck),"penetration":game.penetration})

@app.route("/round_eval", methods=["GET"])
def round_evaluate():
    return jsonify(game.round_eval())

@app.route("/sidebet_eval", methods = ["GET"])
def eval_sidebet():
    return jsonify(game.sidebet_eval())

@app.route("/penetration", methods=["GET"])
def penetration():
    return jsonify(game.penetration_checker())

@app.route("/shoe_status", methods=["GET"])
def shoe_status():
    remaining = len(game.deck)
    total = 312  
    red_index = int(total * game.penetration)  
    return jsonify({"remaining": remaining, "total": total, "red_index": red_index})

@app.route("/reset", methods = ["POST"])
def next_round():
    game.reset()
    game.round +=1
    return jsonify({"message": "Next round started", "round": game.round})

@app.route("/", methods=["GET"])
def status_checker():
    return jsonify({"status": "Blackjack running."})

@app.route("/debugger", methods= ["GET"])
def debugger():
    return jsonify({"dealer":game.dealer, "deck_left": len(game.deck), "players": game.players, "round": game.round, "penetration": round(game.penetration, 2)})

@app.route("/game")
def game():
    return render_template("BlackJack.html")

@app.route("/balance", methods=["GET"])
def get_balance():
    return jsonify({"balance": 1000})

if __name__ == "__main__":
    app.run(debug=True)
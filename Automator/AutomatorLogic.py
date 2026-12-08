from Automator import Counting, running_count
import csv
import random

logfile = open('blackjack_log.csv', 'w', newline ='')
csv_writer = csv.writer(logfile)
csv_writer.writerow(['Round', 'Player Hand', 'Dealer Hand', 'Penetration', 'Bet', 'Win Amount', 'Loss amount'])

round_number = 1

def deal_card():
    global final_shoe, running_count
    if not final_shoe:
        print("Deck exhausted, reshuffling...")
        final_shoe = card_values.reshuffle()
        running_count = 0
    card = final_shoe.pop()
    running_count += Counting.count_value(card)
    return card

class Shoe: #This class is supposed to define the deck into diamonds, hearts, spades, clubs, and the numebrs. Then it will order it into a deck. Since BlackJack is usually a 6 deck game, this makes a 6 deck shoe.
    @staticmethod
    def six_deck_shoe():
        suits = ['diamonds', 'hearts', 'spades', 'clubs'] #Number os suits in the deck
        numbers = ['2','3','4','5','6','7','8','9','10','J','Q','K','A'] #Card numnbers
        one_deck = [number + ' of ' + suit for suit in suits for number in numbers] #Making of a deck
        shoe = one_deck * 6 #Since blackjack in Casinos are usually a 6 deck game, this makes it a 6 deck 
        return shoe

class FirstCut: #This cuts the shoe into 4 parts
    @staticmethod
    def f_cut(shoe): 
        total = len(shoe)
        if total < 4:
            return shoe
        cuts = sorted(random.sample(range(1,total),3)) #Sorting the cuts into random samples
        return[shoe[:cuts[0]],shoe[cuts[0]:cuts[1]],shoe[cuts[1]:cuts[2]],shoe[cuts[2]:]] #4 cuts

class Shuffler: #Shuffle module
    @staticmethod
    def riffShuff(shoe,flips): #Riffle shuffle
        new_cards = shoe[:]
        for _ in range(flips):
            cut = int(len(new_cards)/2 + random.choice([-1,1]) * random.randint(0, len(shoe)//10)) #Cuts the shoe into random pieces
            first_half = new_cards[:cut] #Since riffle shuffle needs 2 parts, it makes a first and half part
            last_half = new_cards[cut:]
            del new_cards[:]
            while first_half and last_half:
                if (random.uniform(0,1) >= len(first_half) / (len(last_half) + 1e-9)/2): #Riffle shuffle and avoid division by 0
                    new_cards.append(last_half.pop(0)) #Riffle Shuffle
                else:
                    new_cards.append(first_half.pop(0)) #Riffle Shuffle
            new_cards.extend(first_half + last_half)
        return new_cards
    
    @staticmethod
    def riff_two_parts(part1,part2,flips): #This module takes 2 stacks that came from the 4 stacks cut, and uses 2 stacks to riffle shuffle
        combined_parts = part1 + part2 
        return Shuffler.riffShuff(combined_parts, flips)
    
    @staticmethod
    def overhandShuffle(shoe,passes): #After a riffle shuffle, the overhand shuffle is used
        main = shoe[:]
        for _ in range(passes):
            temp_shoe = []
            while main:
                cut_size= random.randint(1,max(1,len(main)//5))
                chunk = [main.pop(0) for _ in range(min(cut_size,len(main)))]
                if random.random() >= 0.1:
                    temp_shoe = chunk + temp_shoe
                else:
                    temp_shoe = temp_shoe + chunk
            main = temp_shoe
        return main
    
    @staticmethod
    def finished_shuffling(parts, riffle_flips = 6, overhand_passes = 6): #6 riffle shuffles and 6 overhand shuffles
        riffled_1 = Shuffler.riff_two_parts(parts[0],parts[1],riffle_flips) #Take 2 parts of the deck
        riffled_2 = Shuffler.riff_two_parts(parts[2],parts[3],riffle_flips) #The other 2 parts of the deck
        overhanded_1 = Shuffler.overhandShuffle(riffled_1, overhand_passes) #Overhand shuffle after riffle
        overhanded_2 = Shuffler.overhandShuffle(riffled_2, overhand_passes)
        shuffled = overhanded_1 + overhanded_2 #Combined deck
        return shuffled

class Randomizer: #This module re-redomizes the deck again
    @staticmethod
    def randomized_deck(shuffled):
        cut_size = random.randint(1,len(shuffled) -1) #-1 to avoid empty set
        part_1 = shuffled[:cut_size]
        part_2  = shuffled[cut_size:]
        if random.random() <0.5: #Simulates the stacking process back into a full deck
            new_shoe = part_1 + part_2
        else:
            new_shoe = part_2 + part_1
        random.shuffle(new_shoe)
        return new_shoe

class final: #Final shuffle module
    @staticmethod
    def final_parts(new_shoe,riffle_flips):
        total = len(new_shoe)
        cuts = sorted(random.sample(range(1,total),3)) #Again cut into 4 parts
        part1 = new_shoe[:cuts[0]]
        part2 = new_shoe[cuts[0]:cuts[1]]
        part3 = new_shoe[cuts[1]:cuts[2]]
        part4 = new_shoe[cuts[2]:]
        parts = [part1,part2,part3,part4]

        stack1 = Shuffler.riff_two_parts(parts[0], parts[1], riffle_flips) #Riffle shuffle 2 parts
        stack2 = Shuffler.riff_two_parts(parts[2], parts[3], riffle_flips) #Riffle shuffle 2 parts

        if random.random() <0.5: #Combination
            complete = stack1 + stack2
        else:
            complete = stack2 + stack1
        return complete

class card_values:
    @staticmethod
    def values(card):
        value = card.split(' ')[0] #Split the card values
        if value in ['J','Q','K']: #Jack, Queen, and Kings are worth 10
            return 10
        elif value =='A': #Aces alone are worth 11
            return 11
        else:
            return int(value)
        
    @staticmethod
    def calc_score(hand):
        total = sum(card_values.values(card) for card in hand) #Suming the values to know what your total is
        aces = sum(1 for card in hand if card.split(' ')[0]=='A') #Aces are worth 11 or 1
        while total > 21 and aces: #If the total is greating than 21, aces are worth 1
            total -=10
            aces -=1
        return total

    @staticmethod
    def reshuffle():
        shoe = Shoe.six_deck_shoe() #deck definition
        parts = FirstCut.f_cut(shoe) #Cuting parts
        shuffled = Shuffler.finished_shuffling(parts, riffle_flips=6,overhand_passes=6) #Shuffling
        combined = Randomizer.randomized_deck(shuffled) #Randomizer
        final_deck = final.final_parts(combined,riffle_flips=6) #The final deck
        global penetration #Deck penetration variable
        penetration = random.uniform(0.1,0.9) #This randomizes the penetration from 10% to 90% penetration, this simulates online blackjack
        return final_deck 

class playernumbers: #Check amount of players
    @staticmethod
    def player_numbers():
        while True:
            try:
                number_players = int(input("Enter number of players (1-7): ")) #Asks how many players
                if 1<= number_players <= 7:
                    return [{"name": f"Player {i+1}", "hand": [], "bet":0, "21+3_bet": 0, "perfect_pair_bet": 0, "balance": 1000000000000000000000000000000000000000000} for i in range(number_players)] #Initialization
                else:
                    print("Enter a number between 1 and 7.") #Number of players
            except ValueError:
                print("Enter valid number")

starting_deck_size = 312
final_shoe = card_values.reshuffle() #Reshuffle when penetration reached
players = [{"name": f"Player {i+1}", "hand": [], "bet": 0, "balance": 1000000000000000000000000000000000000000000} for i in range(0)]
round_number = 1 #The rounds

def format_card(card):
    if card.lower() == "back":
        return "BACK"
    value, suit = card.split(' of ')
    suit_initial = {"spades": "S", "hearts": "H", "diamonds": "D", "clubs": "C"}
    return value + suit_initial[suit]

while True:
    print(f"\n----------Round {round_number}----------") #Round number
    print(f"\n Penetration percentage {penetration}")

    players = [p for p in players if p['balance']>0]
    if not players:
        print("You lose")
        break

    results = []

    for p in players:
        p['split_count'] = 0 #for splitting hands
        p['hands'] = []
        p['insurance'] = False

    if (len(final_shoe)<starting_deck_size *(1-penetration)): #Deck penetration condition for reshuffling
        print(f"Deck penetration reached. Reshuffling")
        final_shoe = card_values.reshuffle()

    for p in players:
        while True:
            try:
                #bet = automator_bet_function()
                if 1 <= bet <= p['balance']: #min bet is 1 and max is player's balance
                    p['bet'] = bet #Player bets
                    p['balance'] -= bet
                    break
                else:
                    print(f"Invalid, minimum is $1, maximum is ${p['balance']}") #Condition to say if the player doesn't have enough to bet
            except ValueError:
                print ("Enter valid number.")

    for p in players:
        p["hand"] = [deal_card(), deal_card()] #Player's hand
    dealer = [deal_card(), deal_card()] #Dealer's hand
    print(f"\n Dealer shows: {format_card(dealer[0])}") #Tells player's what the dealer shows

    if dealer[0].startswith('A'):
        for p in players:
            if p['balance'] >= p['bet'] // 2:
                insurance_bet = p['bet'] // 2
                p['balance'] -= insurance_bet
                if card_values.calc_score(dealer) == 21 and len(dealer) == 2:
                    p['balance'] += insurance_bet * 3
                    p['insurance'] = True
                    p['bet'] = 0
                else:
                    p['insurance'] = False

    dealer_blackjack = card_values.calc_score(dealer) == 21 and len(dealer) == 2

    for p in players:
        player_score = card_values.calc_score(p['hand']) #player blackjack calculation
        if player_score == 21 and len(p['hand']) ==2: 
            if dealer_blackjack:
                print(f"{p['name']} Push.  Hand: {[format_card(c) for c in p['hand']]}") #In online casinos if the dealer also has blackjack, you push
                p['balance'] += p['bet']
                p['bet'] = 0
            else:
                print(f"{p['name']} has blackjack, win 3:2. Hand: {[format_card(c) for c in p['hand']]}")
                p['balance'] += int(p['bet']*2.5) #If you have blackjack and dealer doesn't win 3:2
            p['bet'] = 0

    if dealer_blackjack: #Dealer blackjack on no insurance
        print(f"Dealer has Blackjack: {[format_card(c) for c in dealer]}")
        for p in players:
            if p['bet'] == 0:
                continue
            
            player_hand = p['hands'][0] if p['hands'] else p['hand']
            player_blackjack = len(player_hand) == 2 and card_values.calc_score(player_hand) == 21

            if player_blackjack:
                print(f"{p['name']} also has Blackjack – Push.")
                p['balance'] += p['bet']  
            else:
                print(f"{p['name']} loses.")
            p['bet'] = 0 

    for p in players:
        if p['bet'] ==0: #Bet initialized as 0
            continue
        print(f"\n {p['name']}'s Turn")

        while True:
            score = card_values.calc_score(p['hand']) #Calculate score on player's hand
            print(f"Hand: {[format_card(c) for c in p['hand']]} (Total: {score})")
            if score >= 21: #This is to check for blackjack
                break
            choice = input('["hit", "stand", "surrender", "double", "split"]: ').lower() #Playing variations

            if choice == "hit": #add extra card onto hand
                p['hand'].append(deal_card())
                score = card_values.calc_score(p['hand'])
                if score >= 21:
                    print(f"Bust Hand: {[format_card(c) for c in p['hand']]}. Total: {score}")
                    results.append((p,p['hand'].copy(),p['bet']))
                    break
                elif score == 21:
                    print(f"21 Hand: {[format_card(c) for c in p['hand']]}")
                    results.append((p,p['hand'].copy(),p['bet']))
                    break
                

            elif choice =="stand": #Stay with current hand
                results.append((p,p['hand'].copy(),p['bet']))
                break

            elif choice == "surrender": #Surrender hand
                surrender_money = p['bet'] // 2
                p['balance'] += surrender_money #Half bet returned
                p['bet'] = 0
                print (f"{p['name']} surrenders, half of the bet returned")
                break

            elif choice == "double": #Double down hand
                if p['balance'] >= p['bet']:
                    p['balance'] -= p['bet']
                    p['bet'] *=2
                    p['hand'].append(deal_card())
                    score = card_values.calc_score(p['hand'])
                    print(f"{p['name']} doubles down. Total: {score}")
                    results.append((p,p['hand'].copy(),p['bet']))
                    break
                else:
                    print("Not enough to double.")

            elif choice == "split": #Split only occurs when both hands have the same card number
                if (p['hand'][0].split()[0] == p['hand'][1].split()[0] and p['balance'] >= p['bet'] and p['split_count'] < 5):
                    p['split_count'] +=1
                    hand1 = [p['hand'][0], deal_card()]
                    hand2 = [p['hand'][1], deal_card()]
                    split_hands = [hand1, hand2]
                    p['hands'] = split_hands.copy()
                    original = p['bet']
                    p['balance'] -=p['bet']

                    i=0
                    while i < len(split_hands):
                        hand = split_hands[i]
                        print(f"\n Split Hand {i+1} for {p['name']}")

                        bet_hand = original

                        while card_values.calc_score(hand) <21:
                            print (f"Hand: {[format_card(c) for c in hand]}. Total: {card_values.calc_score(hand)}")
                            invalid_count = 0
                            while True:
                                action = input("Hit, stand, split, or double? ").lower()
                                if action in ["hit", "stand", "split", "double"]:
                                    break
                                print("Invalid action.")
                                invalid_count += 1
                                if invalid_count >= 3:
                                    print("Too many invalid inputs. Standing by default.")
                                    action = "stand"
                                    break

                            if action =="hit":
                                hand.append(deal_card())
                                continue

                            elif action == "stand":
                                print(f"Current hand is: {[format_card(c) for c in hand]}")
                                break

                            elif action == "double": 
                                if p['balance'] >= original:
                                    p['balance'] -= original
                                    hand.append(deal_card())
                                    score = card_values.calc_score(hand)
                                    print(f"{p['name']} doubles down.")
                                    print(f"Hand: {[format_card(c) for c in hand]}. Total: {score}")
                                    if score > 21:
                                        print("Bust")
                                    bet_hand = original *2
                                    break
                                else:
                                    print("Not enough to double.")

                            elif action == "split":
                                if (hand[0].split()[0] == hand[1].split()[0] and p['balance'] >= original and p['split_count']< 5):
                                    p['split_count'] +=1
                                    new_hand1 = [hand[0], deal_card()]
                                    new_hand2 = [hand[1], deal_card()]
                                    split_hands[i] = new_hand1
                                    split_hands.insert(i+1, new_hand2)
                                    p['balance'] -=original
                                    continue
                                else:
                                    print("Cannot split, limit reached")
                            else:
                                print("Invalid action.")

                        results.append((p, hand.copy(), bet_hand))
                        i +=1
                    break
                else:
                    print("Cannot split: cards do not match, low balance, or max splits reached")

    print("\n Dealer's Turn")   #Dealer's turn
    while card_values.calc_score(dealer) <17:
        dealer.append(deal_card())
    dealer_score = card_values.calc_score(dealer)
    print(f"Dealer has: {[format_card(c) for c in dealer]}. Total: {dealer_score}")

    for p, hand, bet in results: #Player's turn
        score = card_values.calc_score(hand)
        print(f"\n{p['name']} {[format_card(c) for c in hand]}. Total: {score}")
        if score >21:
            win_amount = 0
            loss_amount = bet
        elif dealer_score > 21 or score > dealer_score:
            win_amount = bet
            loss_amount =0
        elif dealer_score > score:
            win_amount =0
            loss_amount = bet
        else:
            win_amount = 0
            loss_amount =0
        p['bet'] = 0
        csv_writer.writerow([round_number,' '.join(hand),' '.join(dealer), round(penetration, 2), bet, win_amount, loss_amount])

    for p in players: #Final balance
        print(f"{p['name']} Balance: ${p['balance']}")

    round_number +=1
    if round_number > 1_000_000:
        break
    round_number += 1
print ("\n Cash out: ") #Cashout if not

for p in players: 
    print(f"{p['name']}: ${p['balance']}") #Player balance reset
    p["hand"] = []
    p["bet"] = 0
    p["insurance"] = False

print("Dealer's full hand:", [format_card(c) for c in dealer])
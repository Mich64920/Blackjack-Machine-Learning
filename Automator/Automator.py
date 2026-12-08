import csv
import random
import os

output_dir = r"C:\Users\Micha\OneDrive\Desktop\Coding\Python ML\BlackJack\Outputs"
os.makedirs(output_dir,exist_ok =True)
output_path = os.path.join(output_dir, "blackjack_simulation.csv")

final_shoe = []
running_count = 0
starting_deck_size = 312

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
        if isinstance(card, list):
            card = card[0]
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
        number_players = 1  # or any number 1–7
        return [{"name": f"Player {i+1}", "hand": [], "bet": 0, "balance": 1000000000000000000000000000000000000000000} for i in range(number_players)]


final_shoe[:] = card_values.reshuffle() #Reshuffle when penetration reached
players = playernumbers.player_numbers()
round_number = 1 #The rounds

def format_card(card):
    if card.lower() == "back":
        return "BACK"
    value, suit = card.split(' of ')
    suit_initial = {"spades": "S", "hearts": "H", "diamonds": "D", "clubs": "C"}
    return value + suit_initial[suit]

class Counting:
    @staticmethod
    def count_value(card):
        value = card.split(' ')[0]
        if value in ['2','3','4','5','6']:
            return 1
        elif value in ['7', '8', '9']:
            return 0
        elif value in ['10','J','Q','K','A']:
            return -1
        else:
            return 0
        
    @staticmethod
    def true_count(final_shoe, running_count):
        decks_remaining = len(final_shoe) /52
        if decks_remaining == 0:
            return 0
        return running_count / decks_remaining

class Bets:
    @staticmethod
    def one_player_bets(true_count, balance):
        if true_count == 1:
            return 75
        elif true_count == 2:
            return 100
        elif true_count == 3:
            return 200
        elif true_count == 4:
            return 400
        elif true_count == 5:
            return 600
        elif true_count >= 6:
            return 800
        else:
            return 50

class Perfect:
    @staticmethod
    def scores(player_hand, dealer_upcard):
        p_score = card_values.calc_score(player_hand)
        d_score = card_values.values(dealer_upcard)
        return p_score, d_score
    
    @staticmethod
    def soft(player_hand):
        total = card_values.calc_score(player_hand)
        ace = any(card.split(' ')[0] == 'A' for card in player_hand)
        return ace and total <= 21 and total != sum(card_values.values(card) for card in player_hand if card.split(' ')[0] != 'A')

    @staticmethod
    def split(player_hand):
        if len(player_hand) != 2:
            return False
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        return rank1 == rank2

    @staticmethod
    def hard_20(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 20 and d_score in [2,3,4,5,6,7,8,9,10,11]:
            return "stand"

    @staticmethod
    def hard_19(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 19 and d_score in [2,3,4,5,6,7,8,9,10,11]:
            return "stand"
    
    @staticmethod
    def hard_18(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 18 and d_score in [2,3,4,5,6,7,8,9,10,11]:
            return "stand"

    @staticmethod
    def hard_17(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 17 and d_score in [2,3,4,5,6,7,8,9,10]:
            return "stand"
        else:
            return "surrender"

    @staticmethod
    def hard_16(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 16 and d_score in [2,3,4,5,6]:
            return "stand"
        elif p_score == 16 and d_score in [9,10,11]:
            return "surrender"
        else:
            return "hit"
    
    @staticmethod
    def hard_15(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 15 and d_score in [2,3,4,5,6]:
            return "stand"
        elif p_score == 15 and d_score in [10,11]:
            return "surrender"
        else:
            return "hit"

    @staticmethod
    def hard_14(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 14 and d_score in [2,3,4,5,6]:
            return "stand"
        elif p_score == 14 and d_score in [10,11]:
            return "surrender"
        else:
            return "hit"
    
    @staticmethod
    def hard_13(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 13 and d_score in [2,3,4,5,6]:
            return "stand"
        elif p_score == 13 and d_score == 11:
            return "surrender"
        else:
            return "hit"

    @staticmethod
    def hard_12(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 12 and d_score in [4,5,6]:
            return "stand"
        elif p_score == 12 and d_score == 11:
            return "surrender"
        else:
            return "hit"

    @staticmethod
    def hard_11(player_hand, dealer_upcard):
        p_score, _ = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 11:
            return "double"
        
    @staticmethod
    def hard_10(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 10 and d_score in [2,3,4,5,6,7,8,9]:
            return "double"
        else:
            return "hit"
    
    @staticmethod
    def hard_9(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 9 and d_score in [3,4,5,6]:
            return "double"
        else:
            return "hit"
        
    @staticmethod
    def hard_8(player_hand, dealer_upcard):
        p_score, _ = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 8:
            return "hit"
    
    @staticmethod
    def hard_7(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 7 and d_score != 11:
            return "hit"
        else:
            return "surrender"
        
    @staticmethod
    def hard_6(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 6 and d_score != 11:
            return "hit"
        else:
            return "surrender"
        
    @staticmethod
    def hard_5(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 5 and d_score != 11:
            return "hit"
        else:
            return "surrender"
        
    @staticmethod
    def hard_4(player_hand, dealer_upcard):
        p_score, _ = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 4:
            return "hit"

    @staticmethod
    def soft_20(player_hand, dealer_upcard):
        p_score, _ = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 20:
            return "stand"

    @staticmethod
    def soft_19(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 19 and d_score == 6:
            return "double"
        else:
            return "stand"                

    @staticmethod
    def soft_18(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 18 and d_score in [2,3,4,5,6]:
            return "double"
        elif p_score == 18 and d_score in [9,10,11]:
            return "hit"
        else:
            return "stand"

    @staticmethod
    def soft_17(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 17 and d_score in [3,4,5,6]:
            return "double"
        else:
            return "hit"

    @staticmethod
    def soft_16(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 16 and d_score in [4,5,6]:
            return "double"
        else:
            return "hit"
        
    @staticmethod
    def soft_15(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 15 and d_score in [4,5,6]:
            return "double"
        else:
            return "hit"
        
    @staticmethod
    def soft_14(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 14 and d_score in [5,6]:
            return "double"
        else:
            return "hit"
        
    @staticmethod
    def soft_13(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        if p_score == 13 and d_score in [5,6]:
            return "double"
        else:
            return "hit"

    @staticmethod
    def split_aces(player_hand):
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == 'A' and rank2 =='A':
            return "split"
    
    @staticmethod
    def split_tens(player_hand):
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == '10' and rank2 =='10':
            return "stand"

    @staticmethod
    def split_9s(player_hand, dealer_upcard):
        d_score = Perfect.scores(player_hand, dealer_upcard)
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == '9' and rank2 =='9' and d_score in [7,10,11]:
            return "stand"
        else:
            return "split"

    @staticmethod
    def split_8s(player_hand):
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == '8' and rank2 =='8':
            return "split"
        
    @staticmethod
    def split_7s(player_hand, dealer_upcard):
        d_score = Perfect.scores(player_hand, dealer_upcard)
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == '7' and rank2 =='7' and d_score in [8,9]:
            return "hit"
        elif rank1 == '7' and rank2 =='7' and d_score in [10,11]:
            return "surrender"
        else:
            return "split"

    @staticmethod
    def split_6s(player_hand, dealer_upcard):
        d_score = Perfect.scores(player_hand, dealer_upcard)
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == '6' and rank2 =='6' and d_score in [7,8,9,10]:
            return "hit"
        elif rank1 == '6' and rank2 =='6' and d_score == 11:
            return "surrender"
        else: 
            return "split"

    @staticmethod
    def split_5s(player_hand, dealer_upcard):
        d_score = Perfect.scores(player_hand, dealer_upcard)
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if (rank1 == '5' and rank2 =='5') and d_score in [10,11]:
            return "hit"
        else:
            return "double"
        
    @staticmethod
    def split_4s(player_hand, dealer_upcard):
        d_score = Perfect.scores(player_hand, dealer_upcard)
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == '4' and rank2 =='4' and d_score in [5,6]:
            return "split"
        else: 
            return "hit"
        
    @staticmethod
    def split_3s(player_hand, dealer_upcard):
        d_score = Perfect.scores(player_hand, dealer_upcard)
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == '3' and rank2 =='3' and d_score in [8,9,10]:
            return "hit"
        elif rank1 == '3' and rank2 =='3' and d_score ==11:
            return "surrender"
        else: 
            return "split"
        
    @staticmethod
    def split_2s(player_hand, dealer_upcard):
        d_score = Perfect.scores(player_hand, dealer_upcard)
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if rank1 == '2' and rank2 =='2' and d_score in [8,9,10]:
            return "hit"
        elif rank1 == '2' and rank2 =='2' and d_score == 11:
            return "surrender"
        else: 
            return "split"

    @staticmethod
    def surr_16(player_hand, dealer_upcard):
        p_score,d_score = Perfect.scores(player_hand,dealer_upcard)
        rank1, _, _ = player_hand[0].partition(' of ')
        rank2, _, _ = player_hand[1].partition(' of ')
        if p_score == 16 and not (rank1 == '8' and rank2 =='8'):
            if d_score in [9,10,11]:
                return "surrender"
            else: 
                return "no surrender"
            
    @staticmethod
    def surr_15(player_hand, dealer_upcard):
        p_score,d_score = Perfect.scores(player_hand,dealer_upcard)
        if p_score == 15 and d_score == 10:
            return "surrender"
        else: 
            return "no surrender"
        
class Card_Counting:
    @staticmethod
    def c_hard_17(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 17 and d_score == 11:
            if tc <=-4:
                return "surrender"
            else: 
                return "stand"
        else:
            return "stand"

    @staticmethod
    def c_hard_16(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 16:
            if d_score in [2,3,4,5,6]:
                negative_indicies = {2:-9, 3:-10, 4:-11, 5:-12, 6:-14}
                if tc <= negative_indicies[d_score]:
                    return "hit"
                else: 
                    return "stand"
            elif d_score == 7: 
                if tc >= 9:
                    return "stand"
                else:
                    return "hit"
            elif d_score == 8:
                if tc >= 7:
                    return "stand"
                else:
                    return "hit"
            elif d_score == 9:
                if tc >= 5:
                    return "stand"
                else:
                    return "hit"
            elif d_score == 10:
                if tc >= 0:
                    return "stand"
                else:
                    return "surrender"
            elif d_score == 11:
                if tc >=3:
                    return "stand"
                else: 
                    return "surrender"
        else: 
            return "hit"
        
    @staticmethod
    def c_hard_15(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 15:
            if d_score in [2,3,4,5,6]:
                return "stand"
            elif d_score == 7:
                if tc >= 10:
                    return "stand"
                else:
                    return "hit"
            elif d_score == 8:
                if tc >= 10:
                    return "stand"
                else:
                    return "hit"
            elif d_score == 9:
                if tc >= 8:
                    return "stand"
                else:
                    return "hit"
            elif d_score == 10: 
                if tc >= 4:
                    return "stand"
                else: 
                    return "surrender"
            elif d_score == 11:
                if tc >= 5:
                    return "stand"
                else:
                    return "surrender"
        else:
            return "hit"

    @staticmethod
    def c_hard_14(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 14: 
            if d_score in [2,3,4,5,6]:
                return "stand"
            elif d_score == 10:
                if tc >= 9:
                    return "stand"
                else: 
                    return "hit"
            else:
                return "hit"

    @staticmethod
    def c_hard_13(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 13:
            if d_score == 2:
                if tc >=0:
                    return "stand"
                else:
                    return "hit"
            elif d_score in [2,3,4,5,6]:
                return "stand"
            else: 
                return "hit"
    
    @staticmethod
    def c_hard_12(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 12: 
            if d_score == 2:
                if tc >= 3:
                    return "stand"
                else:
                    return "hit"
            elif d_score == 3:
                if tc>=1:
                    return "stand"
                else:
                    return "hit"
            elif d_score == 4:
                if tc >= 0:
                    return "stand"
                else: 
                    return "hit"
            elif d_score in [5,6]:
                return "stand"
            else: 
                return "hit"
            
    @staticmethod
    def c_hard_11(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 11:
            if d_score in [2,3,4,5,6,7,8,9,10]:
                return "double"
            elif d_score == 11:
                if tc>=0:
                    return "double"
                else: 
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"
    
    @staticmethod
    def c_hard_10(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 10:
            if d_score in [2, 3, 4, 5, 6, 7, 8, 9]:
                return "double"
            elif d_score == 10:
                if tc >= 4:
                    return "double"
                else:
                    return "hit"
            elif d_score == 11:  
                if tc >= 3:
                    return "double"
                else:
                    return "hit"
            else:
                return "hit"

    @staticmethod
    def c_hard_9(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)  
        if p_score == 9:
            if d_score == 2:
                if tc >= 1:
                    return "double"
                else:
                    return "hit"
            elif d_score in [3, 4, 5, 6]:
                return "double"
            else:
                return "hit"

    @staticmethod
    def c_hard_8(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 8:
            if d_score == 2 and tc >= 13:
                return "double"
            elif d_score == 3 and tc >= 9:
                return "double"
            elif d_score == 4 and tc >= 5:
                return "double"
            elif d_score == 5 and tc >= 3:
                return "double"
            elif d_score == 6 and tc >= 1:
                return "double"
            else:
                return "hit"

    @staticmethod
    def c_hard_7(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 7:
            if d_score == 2 and tc >= 16:
                return "double"
            elif d_score == 3 and tc >= 12:
                return "double"
            elif d_score == 4 and tc >= 9:
                return "double"
            elif d_score == 5 and tc >= 8:
                return "double"
            else:
                return "hit"
    
    @staticmethod
    def c_hard_6(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 6:
            if d_score == 2 and tc >= 20:
                return "double"
            elif d_score == 3 and tc >= 15:
                return "double"
            elif d_score == 4 and tc >= 11:
                return "double"
            elif d_score == 5 and tc >= 12:
                return "double"
            else:
                return "hit"
    
    @staticmethod
    def c_hard_5(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 5:
            if d_score == 2 and tc >= 20:
                return "double"
            elif d_score == 3 and tc >= 15:
                return "double"
            elif d_score == 4 and tc >= 12:
                return "double"
            elif d_score == 5 and tc >= 13:
                return "double"
            else:
                return "hit"
    
    @staticmethod
    def c_soft_20(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 20:
            if d_score == 2 and tc >= 10:
                return "double"
            elif d_score == 3 and tc >= 8:
                return "double"
            elif d_score == 4 and tc >= 6:
                return "double"
            elif d_score == 5 and tc >= 5:
                return "double"
            elif d_score == 6 and tc >= 4:
                return "double"
            else:
                return "stand"
    
    @staticmethod
    def c_soft_19(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 19:
            if d_score == 2 and tc >= 8:
                return "double"
            elif d_score == 3 and tc >= 5:
                return "double"
            elif d_score == 4 and tc >= 3:
                return "double"
            elif d_score == 5 and tc >= 1:
                return "double"
            elif d_score == 6 and tc >= 0:
                return "double"
            else:
                return "stand"
    
    @staticmethod
    def c_soft_18(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 18:
            if d_score == 2 and tc >= 0:
                return "double"
            elif d_score == 3 and tc <= -1:
                return "double"
            elif d_score == 4 and tc <= -2:
                return "double"
            elif d_score == 5 and tc <= -6:
                return "double"
            elif d_score == 6 and tc <= -10:
                return "double"
            else:
                return "stand" if d_score in [2, 3, 4, 5, 6, 7, 8] else "hit"

    @staticmethod
    def c_soft_17(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 17:
            if d_score == 2 and tc >= 2:
                return "double"
            elif d_score == 3 and tc >= 0:
                return "double"
            elif d_score == 4 and tc <= -4:
                return "double"
            elif d_score == 5 and tc <= -8:
                return "double"
            elif d_score == 6 and tc <= -14:
                return "double"
            else:
                return "hit"

    @staticmethod
    def c_soft_16(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 16:
            if d_score == 2 and tc >= 18:
                return "double"
            elif d_score == 3 and tc >= 7:
                return "double"
            elif d_score == 4 and tc >= 3:
                return "double"
            elif d_score == 5 and tc <= -3:
                return "double"
            elif d_score == 6 and tc <= -6:
                return "double"
            else:
                return "hit"
    
    @staticmethod
    def c_soft_15(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 15:
            if d_score == 2 and tc >= 14:
                return "double"
            elif d_score == 3 and tc >= 6:
                return "double"
            elif d_score == 4 and tc >= 1:
                return "double"
            elif d_score == 5 and tc <= -1:
                return "double"
            elif d_score == 6 and tc <= -5:
                return "double"
            else:
                return "hit"
    
    @staticmethod
    def c_soft_14(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 14:
            if d_score == 2 and tc >= 12:
                return "double"
            elif d_score == 3 and tc >= 5:
                return "double"
            elif d_score == 4 and tc >= 1:
                return "double"
            elif d_score == 5 and tc <= -4:
                return "double"
            elif d_score == 6 and tc <= -5:
                return "double"
            else:
                return "hit"
    
    @staticmethod
    def c_soft_13(player_hand, dealer_upcard):
        p_score, d_score = Perfect.scores(player_hand, dealer_upcard)
        tc = Counting.true_count(final_shoe, running_count)
        if p_score == 13:
            if d_score == 2 and tc >= 12:
                return "double"
            elif d_score == 3 and tc >= 7:
                return "double"
            elif d_score == 4 and tc >= 3:
                return "double"
            elif d_score == 5 and tc <= 0:
                return "double"
            elif d_score == 6 and tc <= -2:
                return "double"
            else:
                return "hit"
    
    @staticmethod
    def c_split_aces(player_hand,dealer_upcard):
        return "split"

    @staticmethod
    def c_split_10s(player_hand,dealer_upcard):
        tc = Counting.true_count(final_shoe, running_count)
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 5 and tc >= 5:
            return "split"
        elif d_score == 6 and tc >= 4:
            return "split"
        else:
            return "stand"
        
    @staticmethod
    def c_split_9s(player_hand,dealer_upcard):
        tc = Counting.true_count(final_shoe, running_count)
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 2 and tc <= -2:
            return "split"
        elif d_score == 3 and tc <=-4:
            return "split"
        elif d_score == 4 and tc <=-5:
            return "split"
        elif d_score == 5 and tc <=-6:
            return "split"
        elif d_score == 6 and tc >= 8:
            return "split"
        elif d_score == 7:
            if tc <8:
                return "split"
            else:
                return "stand"
        elif d_score == 8 and tc <=-9:
            return "split"
        elif d_score == 9 and tc >= 1:
            return "split"
        else:
            return "stand"
    
    @staticmethod
    def c_split_8s(player_hand,dealer_upcard):
        return "split"

    @staticmethod
    def c_split_7s(player_hand,dealer_upcard):
        tc = Counting.true_count(final_shoe, running_count)
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 2 and tc <= -10:
            return "split"
        elif d_score == 3 and tc <=-11:
            return "split"
        elif d_score == 4 and tc <=-13:
            return "split"
        elif d_score == 5 and tc <=-14:
            return "split"
        elif d_score == 6 and tc <=-16:
            return "split"
        elif d_score in [10,11]:
            return "surrender"
        else:
            return "hit"
    
    @staticmethod
    def c_split_6s(player_hand,dealer_upcard):
        tc = Counting.true_count(final_shoe, running_count)
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 2 and tc <= -2:
            return "split"
        elif d_score == 3 and tc <=-4:
            return "split"
        elif d_score == 4 and tc <=-6:
            return "split"
        elif d_score == 5 and tc <=-8:
            return "split"
        elif d_score == 6 and tc <=-10:
            return "split"
        elif d_score in [7,8,9,10]:
            return "hit"
        else:
            return "surrender"
    
    @staticmethod
    def c_split_5s(player_hand,dealer_upcard):
        d_score = Perfect.scores(player_hand, dealer_upcard)
        return "stand"
    
    @staticmethod
    def c_split_4s(player_hand,dealer_upcard):
        tc = Counting.true_count(final_shoe, running_count)
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 2 and tc >= 14:
            return "split"
        elif d_score == 3 and tc >=6:
            return "split"
        elif d_score == 4 and tc >=1:
            return "split"
        elif d_score == 5 and tc <=-1:
            return "split"
        elif d_score == 6 and tc <=-6:
            return "split"
        else:
            return "hit"
    
    @staticmethod
    def c_split_3s(player_hand,dealer_upcard):
        tc = Counting.true_count(final_shoe, running_count)
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 2 and tc >= 0:
            return "split"
        elif d_score == 3 and tc <=-3:
            return "split"
        elif d_score == 4 and tc <=-7:
            return "split"
        elif d_score == 5 and tc <=-9:
            return "split"
        elif d_score == 6 and tc <=-11:
            return "split"
        elif d_score == 7:
            if tc <4:
                return "split"
            else:
                return "stand"
        elif d_score in [8,9,10]:
            return "hit"
        else:
            return "surrender"
    
    @staticmethod
    def c_split_2s(player_hand,dealer_upcard):
        tc = Counting.true_count(final_shoe, running_count)
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 2 and tc <= -2:
            return "split"
        elif d_score == 3 and tc <= -5:
            return "split"
        elif d_score == 4 and tc <= -7:
            return "split"
        elif d_score == 5 and tc <=-9:
            return "split"
        elif d_score == 6 and tc <=-11:
            return "split"
        elif d_score == 7:
            if tc < 5:
                return "split"
            else:
                return "stand"
        elif d_score in [8,9,10]:
            return "hit"
        else:
            return "surrender"
    
    @staticmethod
    def ex_10_7(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 11 and ranks == ['10','7']:
            index = -4
            if true_count >= index:
                return "stand"
            else:
                return "hit"
        else:
            return "stand"
    
    @staticmethod
    def ex_9_8(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 11 and ranks == ['9','8']:
            index = -4
            if true_count >= index:
                return "stand"
            else:
                return "hit"
        else:
            return "stand"

    @staticmethod
    def ex_10_6(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['10','6']:
            index_table = {2:-9, 3:-10, 4:-11, 5:-12, 6:-14, 7:9,8:8, 9:5, 10:1, 11:4}
            index = index_table[d_score]
            if true_count >= index:
                return "stand"
            else:
                return "hit"
        else:
            return "stand"
    
    @staticmethod
    def ex_9_7(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['9','7']:
            index_table = {2:-9, 3:-10, 4:-11, 5:-12, 6:-14, 7:10,8:8, 9:5, 10:0, 11:4}
            index = index_table[d_score]
            if true_count >= index:
                return "stand"
            else:
                return "hit"
        else:
            return "stand"
        
    @staticmethod
    def ex_8_8(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['8','8']:
            actions = {2:'split', 3:'split', 4:'split', 5:'split', 6:'split', 7:'split',8:'split', 9:'split', 10:'split', 11:'hit/split'}
            return actions[d_score]
        else:
            return "split"

    @staticmethod
    def ex_10_5(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['10','5']:
            index_table = {2:-6, 3:-7, 4:-8, 5:-9, 6:-11, 7:10,8:10, 9:8, 10:4, 11:5}
            index = index_table[d_score]
            if true_count >= index:
                return "stand"
            else:
                return "hit"
        else:
            return "stand"    
    
    @staticmethod
    def ex_9_6(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['9','6']:
            index_table = {2:-6, 3:-7, 4:-8, 5:-9, 6:-11, 7:11,8:10, 9:8, 10:4, 11:5}
            index = index_table[d_score]
            if true_count >= index:
                return "stand"
            else:
                return "hit"
        else:
            return "stand"

    @staticmethod
    def ex_8_7(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['8','7']:
            index_table = {2:-5, 3:-6, 4:-7, 5:-8, 6:-11, 7:11,8:11, 9:9, 10:4, 11:5}
            index = index_table[d_score]
            if true_count >= index:
                return "stand"
            else:
                return "hit"
        else:
            return "stand"

    @staticmethod
    def ex_10_4(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['10','4']:
            if d_score in [2,3,4,5,6,7]:
                index_table = {2:-3, 3:-5, 4:-6, 5:-7, 6:-9, 7:17}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"
        
    @staticmethod
    def ex_9_5(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['9','5']:
            if d_score in [2,3,4,5,6,7]:
                index_table = {2:-3, 3:-4, 4:-5, 5:-7, 6:-9, 7:18}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"
        
    @staticmethod
    def ex_8_6(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['8','6']:
            if d_score in [2,3,4,5,6,7]:
                index_table = {2:-3, 3:-5, 4:-6, 5:-7, 6:-9, 7:18}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"
    
    @staticmethod
    def ex_7_7(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['7','7']:
            if d_score in [2,3,4,5,6]:
                return "hit/split"
            elif d_score == 7:
                return "split"
            else:
                index_table = {8:20, 9:11, 10:8, 11:8}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
        else:
            return "split"
    
    @staticmethod
    def ex_10_3(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['10','3']:
            if d_score in [2,3,4,5,6,11]:
                index_table = {2:0, 3:-1, 4:-3, 5:-4, 6:-6, 11:16}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_9_4(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['9','4']:
            if d_score in [2,3,4,5,6,11]:
                index_table = {2:0, 3:-1, 4:-3, 5:-4, 6:-6, 11:16}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_8_5(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['8','5']:
            if d_score in [2,3,4,5,6,11]:
                index_table = {2:1, 3:-2, 4:-4, 5:-5, 6:-7, 11:15}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_7_6(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['7','6']:
            if d_score in [2,3,4,5,6,11]:
                index_table = {2:-1, 3:-2, 4:-4, 5:-5, 6:-7, 11:14}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"
    
    @staticmethod
    def ex_10_2(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['10','2']:
            if d_score in [2,3,4,5,6]:
                index_table = {2:3, 3:2, 4:0, 5:-1, 6:-2}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"
    
    @staticmethod
    def ex_9_3(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['9','3']:
            if d_score in [2,3,4,5,6]:
                index_table = {2:3, 3:1, 4:0, 5:-1, 6:-3}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_8_4(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['8','4']:
            if d_score in [2,3,4,5,6]:
                index_table = {2:3, 3:1, 4:0, 5:-1, 6:-3}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_7_5(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['7','5']:
            if d_score in [2,3,4,5,6]:
                index_table = {2:2, 3:1, 4:0, 5:-1, 6:-3}
                index = index_table[d_score]
                if true_count >= index:
                    return "stand"
                else:
                    return "hit"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_6_6(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['6','6']:
            if d_score in [2,3,4,5,6]:
                return "hit/split"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_9_2(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['9','2']:
            index_table = {2:-11, 3:-12, 4:-13, 5:-14, 6:-15,7:-8,8:-6,9:-4,10:-4,11:0}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_8_3(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['8','3']:
            index_table = {2:-11, 3:-12, 4:-13, 5:-14, 6:-15,7:-9,8:-6,9:-4,10:-4,11:0}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_7_4(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['7','4']:
            index_table = {2:-11, 3:-12, 4:-13, 5:-14, 6:-15,7:-9,8:-6,9:-4,10:-4,11:0}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_6_5(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['6','5']:
            index_table = {2:-11, 3:-12, 4:-13, 5:-14, 6:-15,7:-9,8:-6,9:-4,10:-4,11:0}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_8_2(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['8','2']:
            index_table = {2:-8, 3:-9, 4:-10, 5:-11, 6:-13,7:-5,8:-3,9:-1,10:4,11:3}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"
        
    @staticmethod
    def ex_7_3(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['7','3']:
            index_table = {2:-8, 3:-9, 4:-10, 5:-11, 6:-13,7:-6,8:-4,9:-1,10:4,11:3}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_6_4(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['6','4']:
            index_table = {2:-8, 3:-9, 4:-10, 5:-11, 6:-13,7:-6,8:-3,9:-1,10:4,11:3}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"
    @staticmethod
    def ex_5_5(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if ranks == ['5','5']:
            index_table = {2:-8, 3:-9, 4:-10, 5:-11, 6:-13,7:-6,8:-4,9:-1,10:4,11:3}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"
        
    @staticmethod
    def ex_7_2(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['2', '7']:
            index_table = {2:0, 3:-1, 4:-2, 5:-4, 6:-6, 7:3, 8:7}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_6_3(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['6', '3']:
            index_table = {2:1, 3:0, 4:-2, 5:-4, 6:-6, 7:3, 8:7}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"
    
    @staticmethod
    def ex_5_4(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['5', '4']:
            index_table = {2:1, 3:0, 4:-2, 5:-4, 6:-6, 7:3, 8:7}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_6_2(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['6', '2']:
            index_table = {2:13, 3:9, 4:5, 5:3, 6:1, 7:14}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_5_3(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['5', '3']:
            index_table = {2:13, 3:9, 4:5, 5:3, 6:1, 7:14}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_4_4(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['4', '4']:
            index_table = {2:13, 3:9, 4:5, 5:3, 6:1, 7:14}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_5_2(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['5', '2']:
            index_table = {3:16, 4:12, 5:9, 6:8}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_4_3(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['4', '3']:
            index_table = {3:16, 4:11, 5:8, 6:8}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_4_2(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['4', '2']:
            index_table = {3:20, 4:15, 5:11, 6:12}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

    @staticmethod
    def ex_3_2(player_hand, dealer_upcard, true_count):
        ranks = sorted([card.split(' ')[0] for card in player_hand])
        d_score = card_values.values(dealer_upcard)
        if ranks == ['3', '2']:
            index_table = {3:20, 4:15, 5:12, 6:13}
            index = index_table[d_score]
            if true_count >= index:
                return "double"
            else:
                return "hit"
        else:
            return "hit"

class CCInsurance:
    @staticmethod
    def take_insurance(true_count, final_shoe, dealer_upcard, player_hand, running_count):
        tc = Counting.true_count(final_shoe, running_count)
        d_score = Perfect.scores(player_hand, dealer_upcard)
        if d_score == 11 and tc >= 3:
            return "insurance"
        else:
            return "no insurance"

def get_legal_actions(hand):
    actions = ["hit", "stand"]
    if len(hand) == 2:
        actions.append("double")
        actions.append("surrender")
        rank1 = hand[0].split(" of ")[0]
        rank2 = hand[1].split(" of ")[0]
        if rank1 == rank2:
            actions.append("split")

    return actions


def simulate_one_action(hand, dealer_upcard, shoe, action):
    player_hand = hand[:]
    dealer_hand = [dealer_upcard]
    local_shoe = shoe[:]

    if not local_shoe:
        return 0.0

    if action not in get_legal_actions(hand):
        return -2.0

    if len(local_shoe) < 10:
        return 0.0

    if action == "hit":
        player_hand.append(local_shoe.pop())

    elif action == "double":
        player_hand.append(local_shoe.pop())

    elif action == "surrender":
        return -0.5

    elif action == "stand":
        pass

    elif action == "split":
        return -0.1

    while hand_value(dealer_hand) < 17:
        dealer_hand.append(local_shoe.pop())

    player_total = hand_value(player_hand)
    dealer_total = hand_value(dealer_hand)

    if player_total > 21:
        return -1.0
    if dealer_total > 21:
        return 1.0
    if player_total > dealer_total:
        return 1.0
    if player_total < dealer_total:
        return -1.0
    return 0.0

def estimate_action_ev(state, action, rollouts=100):
    total = 0.0
    for _ in range(rollouts):
        sim_hand = state["hand"][:]
        sim_shoe = state["shoe"][:]
        random.shuffle(sim_shoe)
        if action not in get_legal_actions(state["hand"]):
            continue

        reward = simulate_one_action(sim_hand, state["dealer_upcard"], sim_shoe, action)
        total += reward

    return total / rollouts


def decide_action(player_hand, dealer_upcard, true_count, final_shoe, running_count, depth =0, split_depth =0):
    if depth > 50:
        print(f"Max decision depth hit on hand: {player_hand} vs {dealer_upcard}")
        return "stand"
    if split_depth >= 4:
        return "stand"

    score = card_values.calc_score(player_hand)
    is_soft = Perfect.soft(player_hand)
    is_pair = Perfect.split(player_hand)

    if is_pair:
        rank = player_hand[0].split(' ')[0]
        cc_method = getattr(Card_Counting, f"c_split_{rank}s", None)
        if cc_method:
            return cc_method(player_hand, dealer_upcard)
        base_method = getattr(Perfect, f"split_{rank}s", None)
        if base_method:
            return base_method(player_hand, dealer_upcard)

    if is_soft:
        cc_method = getattr(Card_Counting, f"c_soft_{score}", None)
        if cc_method:
            return cc_method(player_hand, dealer_upcard)
        base_method = getattr(Perfect, f"soft_{score}", None)
        if base_method:
            return base_method(player_hand, dealer_upcard)

    cc_method = getattr(Card_Counting, f"c_hard_{score}", None)
    if cc_method:
        return cc_method(player_hand, dealer_upcard)
    base_method = getattr(Perfect, f"hard_{score}", None)
    if base_method:
        return base_method(player_hand, dealer_upcard)

    return "stand"

def hardened_decide_action(player_hand,dealer_upcard,true_count,final_shoe,running_count,depth,split_depth,p,bet,max_splits=4):
    action = decide_action(player_hand,dealer_upcard,true_count,final_shoe,running_count,depth,split_depth)

    can_split = (len(player_hand) == 2 and player_hand[0][0] == player_hand[1][0] and split_depth < max_splits and p["balance"] >= bet)
    can_double = (len(player_hand) == 2 and p["balance"] >= bet)
    can_surrender = len(player_hand) == 2

    if action == "split" and not can_split:
        return "hit"
    if action == "double" and not can_double:
        return "hit"
    if action == "surrender" and not can_surrender:
        return "hit"
    if action in ("hit", "stand"):
        return action
    return "stand"


def log_rounds(csv_writer, players, dealer, round_number, shoe):
    global penetration
    for p in players:
        for i, entry in enumerate(p['results']):
            if entry is None:
                continue
            result, hand = entry

            csv_writer.writerow([round_number,hand,dealer, result,p['balance'],p.get('true_count', 0),p['bet'],p.get('insurance', False),p.get('blackjack', False),penetration, "; ".join(p['actions'])])


def hand_value(hand):
    value = 0
    aces = 0

    for card in hand:
        rank = card.split(' ')[0]
        if rank in ['J', 'Q', 'K', '10']:
            value += 10
        elif rank == 'A':
            aces += 1
            value += 11  
        else:
            value += int(rank)
    while value > 21 and aces:
        value -= 10
        aces -= 1
    return value


def is_blackjack(hand):
    return len(hand) == 2 and hand_value(hand) == 21


def deal_card():
    global final_shoe, running_count
    if len(final_shoe) <= int(starting_deck_size * penetration):
        final_shoe[:] = card_values.reshuffle()
        running_count = 0
        print("Reshuffle")
    if not final_shoe:
        raise RuntimeError("Tried to deal card from empty shoe")
    card = final_shoe.pop()
    running_count += Counting.count_value(card)
    return card



def simulate_blackjack_round(round_number, players, final_shoe, csv_writer):
    dealer = None
    round_over = False
    try:
        split_depth =0
        global running_count

        if len(final_shoe) < penetration or len(final_shoe) < (2*len(players)+2):  
            print("Deck exhausted, reshuffling...")
            final_shoe.clear()
            final_shoe[:] = card_values.reshuffle()
            running_count = 0   

        true_count = Counting.true_count(final_shoe, running_count)
        dealer = [deal_card(), deal_card()]
        dealer_upcard = dealer[0]
        dealer_blackjack = is_blackjack(dealer)

        for p in players:
            p['hand'] = [deal_card(), deal_card()]
            p['bet'] = Bets.one_player_bets(true_count, p['balance'])
            p['original_bet'] = p['bet']
            p['hands'] = [p['hand']]
            p['results'] = []
            p['insurance_bet'] = 0
            p['true_count'] = true_count
            split_depths = [0]* len(p['hands'])
            p['actions'] = []

            if dealer_upcard[0] == 'A':
                if p['balance'] >= p['bet'] / 2:
                    if CCInsurance.take_insurance(true_count, dealer_upcard, p['hand'], final_shoe, running_count): 
                        p['insurance_bet'] = p['bet'] / 2
                        p['balance'] -= p['insurance_bet']

        if dealer_blackjack:
            for p in players:
                if is_blackjack(p['hand']):
                    p['results'].append(('Push', p['hand']))
                else:
                    loss = p['bet']
                    if p['insurance_bet'] > 0:
                        p['balance'] += p['insurance_bet'] * 2
                        loss -= p['insurance_bet']
                    p['balance'] -= loss
                    p['results'].append(('Dealer Blackjack', p['hand']))
            round_over = True

        for p in players:
            hand_index = 0
            while hand_index < len(p['hands']):
                hand = p['hands'][hand_index]
                split_depth = split_depths[hand_index]
                bet = p['bet']
                can_split = True
                has_doubled = False
                hand_active = True
                has_doubled = False
                depth = 0

                while hand_active:
                    print(f"Deciding action for hand: {hand}, dealer: {dealer_upcard}")
                    prev_hand = hand[:]
                    action = hardened_decide_action(hand, dealer_upcard, true_count, final_shoe, running_count, depth = 1, split_depth = split_depth, p=p, bet=bet)
                    print(f"Round {round_number}: dealer={dealer} hands={p['hands']}")
                    state_snapshot = {"hand": hand[:], "dealer_upcard": dealer_upcard, "shoe": final_shoe[:], "running_count": running_count, "true_count": true_count}
                    legal_actions = ["hit", "stand", "double", "split", "surrender"]
                    try:
                        state_snapshot = {"hand": hand[:], "dealer_upcard": dealer_upcard,"shoe": final_shoe[:],}
                        legal_actions = ["hit", "stand", "double", "split", "surrender"]
                        evs = {}
                        for a in legal_actions:
                            evs[a] = estimate_action_ev(state_snapshot, a)
                        best_action = max(evs, key=evs.get)

                    except Exception as ev_err:
                        error_count += 1
                        if error_count <= 5:
                            print("EV error:", ev_err)
                        best_action = action
                    action = best_action

                    p["actions"].append(best_action)

                    if action == 'surrender':
                        p['balance'] -= bet / 2
                        p['results'].append(('Surrender', hand))
                        hand_active = False

                    elif action == 'split' and can_split and len(p['hands']) < 4:
                        if hand[0][0] == hand[1][0] and p['balance'] >= bet:
                            p['balance'] -= bet
                            new1 = [hand[0], deal_card()]
                            new2 = [hand[1], deal_card()]
                            p['hands'][hand_index] = new1
                            p['hands'].insert(hand_index + 1, new2)
                            split_depths[hand_index] = split_depth + 1
                            split_depths.insert(hand_index + 1, split_depth + 1)
                            hand_active = False  

                    elif action == 'double' and not has_doubled:
                        p['balance'] -= bet
                        bet *= 2
                        hand.append(deal_card())
                        if hand_value(hand) > 21:
                            p["results"].append(("Bust", hand))
                        hand_active = False

                    elif action == 'hit':
                        hand.append(deal_card())
                        if hand_value(hand) > 21:
                            p['results'].append(('Bust', hand))
                            hand_active = False
                        else:
                            depth += 1
                            continue

                    elif action == 'stand':
                        hand_active = False
                    
                    else:
                        hand_active = False
                    
                    if hand_active and hand == prev_hand and action not in ("stand", "surrender"):
                        print("FORCED STAND")
                        hand_active = False

                hand_index += 1
            if round_over:
                return True, dealer

        while hand_value(dealer) < 17:
            dealer.append(deal_card())
        dealer_value = hand_value(dealer)

        for p in players:
            for hand in p['hands']:
                val = hand_value(hand)
                if val > 21:
                    continue 
                elif dealer_value > 21 or val > dealer_value:
                    p['balance'] += p['bet']
                    p['results'].append(('Win', hand))
                elif val < dealer_value:
                    p['balance'] -= p['bet']
                    p['results'].append(('Lose', hand))
                else:
                    p['results'].append(('Push', hand))
        return True, dealer
    except Exception as e:
        print(f"[simulate_blackjack_round] internal error in round {round_number}: {e}")
        return False, dealer

for p in players: 
    print(f"{p['name']}: ${p['balance']}") 
    p["hand"] = []
    p["bet"] = 0
    p["insurance"] = False

logfile = open('blackjack_log.csv', 'w', newline ='')

if __name__ == "__main__":
    with open(output_path, "w", newline="") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Round", "Player Hand", "Dealer","Result","Balance", "True Count", "Bet", "Insurance", "Blackjack", "Penetration", "Actions"])

        players = playernumbers.player_numbers()
        final_shoe[:] = card_values.reshuffle()
        round_number = 1
        TOTAL_ROUNDS = 450_000
        for round_number in range(1, TOTAL_ROUNDS + 1):
            if round_number % 450000 == 0:
                print(f"Completed {round_number} rounds")
                csvfile.flush()
            try:
                success, dealer = simulate_blackjack_round(round_number, players, final_shoe, writer)
                log_rounds(writer, players, dealer, round_number, final_shoe)
                if not success:
                    continue
            except Exception as e:
                print(f"Error in round {round_number}: {e}")
                continue
        print("File saved to:", os.path.abspath("blackjack_simulation.csv"))
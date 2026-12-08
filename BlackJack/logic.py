import random

round_number = 1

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

class side_bets:
    @staticmethod
    def twenty_one_plus_three(player_hand, dealer_card): #21+3 side bet
        values = [card.split(' ')[0] for card in player_hand + [dealer_card]] #Splits the values of player hand adding with dealer hand
        suits = [card.split(' ')[-1] for card in player_hand + [dealer_card]] #Splits the values of player hand adding with dealer hand

        true_values = {'2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '10': 10, 'J': 11, 'Q': 12, 'K': 13, 'A': 14} #Card values

        numeric = sorted(true_values[v] for v in values) #This sorts the values

        flush = len(set(suits)) == 1 #Flushes are when the set of suits are the same
        straight = numeric[2] - numeric[0] == 2 and len(set(numeric)) ==3 #This is to check if it is a striaght meaning something like 2,3,4
        three_of_a_kind = len(set(values)) == 1 #three of a kind is when the values all are in the same set
        suited_three_of_a_kind = three_of_a_kind and flush #Suited three of a kind are 3 of the same cards in the same suit

        if suited_three_of_a_kind:
            return 100 #payout
        elif straight and flush:
            return 40 #payout
        elif three_of_a_kind:
            return 30 #payout
        elif straight:
            return 10 #payout
        elif flush:
            return 5 #payout
        else: 
            return 0 #payout
        
    @staticmethod
    def perfect_pairs(player_hand): #Perfect pair side bet
        if len(player_hand) <2: #This limits the player hand if the player's hand is less than 2 cards, no side bet
                return 0
        number1, suit1 = player_hand[0].split(' of ') #remove the of and place into numbers and suits
        number2, suit2 = player_hand[1].split(' of ')

        if number1 != number2: #If the number of the first card is not the same as the number of the second card, they are not a pair
            return 0
            
        same_suit = suit1 == suit2 #Same suit condition
        same_color = (suit1 in ['hearts', 'diamonds'] and suit2 in ['hearts', 'diamonds']) or (suit1 in ['spades', 'clubs'] and suit2 in ['spades', 'clubs']) #Check if it's reds or blacks

        if same_suit:  
            return 30 #payout
        elif same_color:
            return 10 #payout
        else:
            return 5 #payout
        
starting_deck_size = 312
final_shoe = card_values.reshuffle() #Reshuffle when penetration reached
def deal_card():
    global final_shoe
    if not final_shoe:
        final_shoe = card_values.reshuffle()
    return final_shoe.pop()
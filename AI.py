import random
import statistics
from math import factorial
import decimal
from decimal import Decimal


PREC = 1000
decimal.getcontext().prec = 1000


def bluff(possible_bid):
    bid = possible_bid + 1
    return bid


class AI:
    def __init__(self, dice):
        self.dice = dice
        self.lives = 5
        self.percentage = Decimal(1)

    def refresh(self):
        self.percentage = 1

    def lose_life(self):
        self.lives -= 1

    def call_liar(self, players, previous_player, bid, face, number_of_players, mode, turn):
        count = 0
        if mode == "standard":
            for j in range(number_of_players):
                for i in range(len(players[j].dice)):
                    if players[j].dice[i] == face:
                        count += 1
        elif mode == "wild":
            for j in range(number_of_players):
                for i in range(len(players[j].dice)):
                    if players[j].dice[i] == face or players[j].dice[i] == 1:
                        count += 1

        if count < bid:
            previous_player.lose_life()
            player_that_lost_life = "previous player"
            turn -= 1
        else:
            self.lose_life()
            player_that_lost_life = "current player"
        return turn, player_that_lost_life

    def make_bid(self, current_bid, turn, total_dice, current_bid_face, players, call_lie_turn, mode):
        call_liar = False
        count = 0
        count2 = 0
        possible_bid = 0
        possible_bid_2 = 0
        possible_bid_face = 0
        possible_bid_face_2 = 0

        active_players = 0
        for i in players:
            if i.lives > 0:
                active_players += 1

        if ((turn == call_lie_turn + 1 or turn == 1) and int(current_bid_face) not in self.dice) and active_players > 2:
            return bluff(current_bid), current_bid_face, call_liar, turn

        num3 = random.randint(1, 1000)
        if num3 <= self.percentage:
            call_liar = True
            return current_bid, current_bid_face, call_liar, turn

        if mode == "standard":
            for i in self.dice:
                if i == int(current_bid_face):
                    count += 1
            if count > 0:
                possible_bid = current_bid + 1
            possible_bid_face = current_bid_face

            face = statistics.mode(self.dice)
            count2 = 0
            for i in self.dice:
                if int(i) == int(face):
                    count2 += 1
            if count2 == 1:
                possible_bid_face_2 = random.choice(self.dice)
            else:
                possible_bid_face_2 = face
            possible_bid_2 = count2
        elif mode == "wild":
            for i in self.dice:
                if i == int(current_bid_face) or i == 1:
                    count += 1
            if count > 0:
                possible_bid = current_bid + 1
            possible_bid_face = current_bid_face

            dice_without_ones = []
            for i in self.dice:
                if i == 1:
                    pass
                else:
                    dice_without_ones.append(i)
            face = statistics.mode(dice_without_ones)
            count2 = 0
            for i in self.dice:
                if int(i) == int(face) or i == 1:
                    count2 += 1

            if count2 == 1:
                possible_bid_face_2 = random.choice(self.dice)
            else:
                possible_bid_face_2 = face
            possible_bid_2 = count2
        if int(possible_bid_face_2) > int(current_bid_face):
            if possible_bid > possible_bid_2:
                bid = possible_bid
                face = possible_bid_face
                count = count
            else:
                bid = possible_bid_2
                face = possible_bid_face_2
                count = count2
        else:
            bid = possible_bid
            face = possible_bid_face
            count = count

        if bid <= current_bid:
            found = False
            new_count = 0
            new_face = 0
            for dice_face in self.dice:
                if int(dice_face) > int(current_bid_face):
                    new_face = dice_face
                    found = True
                    break
            if found:
                if mode == "standard":
                    for i in self.dice:
                        if i == new_face:
                            new_count += 1
                    self.percentage = Decimal(self.percentage) / Decimal(3)
                    return new_count, new_face, call_liar, turn
                if mode == "wild":
                    for i in self.dice:
                        if int(i) == int(new_face) or int(i) == 1:
                            new_count += 1
                    self.percentage = Decimal(self.percentage) / Decimal(3)
                    return new_count, new_face, call_liar, turn
            else:
                n = total_dice - self.lives
                p = 1 / 6
                k = current_bid - count
                try:
                    chance = ((factorial(n)/(factorial(k) * factorial(n-k))) * (p**k) * ((1-p)**(n-k))) * 100
                except ValueError:
                    call_liar = True
                else:
                    chance = round(chance)
                    num = random.randint(1, 100)
                    if num <= chance:
                        bid = bluff(current_bid)
                        face = current_bid_face
                    else:
                        num2 = random.randint(1, 4)
                        if num2 == 1:
                            bid = bluff(current_bid)
                            face = current_bid_face
                        else:
                            call_liar = True

        self.percentage = Decimal(self.percentage) * (Decimal(2)**(Decimal(7)-Decimal(total_dice)/Decimal(active_players))**Decimal(current_bid))
        return bid, face, call_liar, turn

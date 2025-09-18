class Player:
    def __init__(self, dice):
        self.dice = dice
        self.lives = 5
        self.count = 0

    def refresh(self):
        self.count = 0

    def get_bid(self, bid_number, bid_face, current_bid, current_bid_face, turn):
        try:
            if (int(bid_number) > current_bid and int(bid_face) == current_bid_face) or int(bid_face) > current_bid_face:
                current_bid = int(bid_number)
                current_bid_face = bid_face
                turn += 1
            return current_bid, current_bid_face, turn
        except TypeError:
            return current_bid, current_bid_face, turn

    def lose_life(self):
        self.lives -= 1

    def call_liar(self, players, previous_player, bid, face, turn, number_of_players, mode):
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

import pygame
import pygame_widgets
from pygame_widgets.dropdown import Dropdown
from pygame_widgets.textbox import TextBox
from pygame_widgets.button import Button
import time
import random
import statistics
from math import factorial
import decimal
from decimal import Decimal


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


MOVE_SPEED = 2
PLAYER_DICE_POSITION = [(491, 705), (613, 705), (735, 705), (857, 705), (979, 705)]
PLAYER2_DICE_POSITION = [(271, 116), (271, 238), (271, 360), (271, 482), (271, 604)]
PLAYER3_DICE_POSITION = [(491, 53), (613, 53), (735, 53), (857, 53), (979, 53)]
PLAYER4_DICE_POSITION = [(1198, 116), (1198, 238), (1198, 360), (1198, 482), (1198, 604)]
PLAYERS_POSITIONS = [PLAYER_DICE_POSITION, PLAYER2_DICE_POSITION, PLAYER3_DICE_POSITION, PLAYER4_DICE_POSITION]


def get_dice(lives):
    dice = []
    for i in range(lives):
        dice.append(random.randint(1, 6))
    return dice


pygame.init()

pygame.font.init()
my_font = pygame.font.SysFont('Comic Sans MS', 30)
my_font2 = pygame.font.SysFont('Comic Sans MS', 60)

window = pygame.display.set_mode((1550, 800))

clock = pygame.time.Clock()

background_ = pygame.image.load("backgrounds/Background.png")
background_1 = pygame.image.load("backgrounds/Background_1.png")
background_2 = pygame.image.load("backgrounds/Background_2.png")
background_3 = pygame.image.load("backgrounds/Background_3.png")
background_4 = pygame.image.load("backgrounds/Background_4.png")
background_turn = [background_1, background_2, background_3, background_4]

background_to_view_dice = pygame.image.load("backgrounds/background for viewing dice.png")
background_after_lie_called = 1
cup_ = pygame.image.load("assets/cup.png")
dice_1 = pygame.image.load("assets/DICE - 1.png")
dice_2 = pygame.image.load("assets/DICE - 2.png")
dice_3 = pygame.image.load("assets/DICE - 3.png")
dice_4 = pygame.image.load("assets/DICE - 4.png")
dice_5 = pygame.image.load("assets/DICE - 5.png")
dice_6 = pygame.image.load("assets/DICE - 6.png")
view_dice_button = pygame.image.load("assets/View dice button.png")
call_lier_button = pygame.image.load("assets/Call lier button.png")
make_bid = pygame.image.load("assets/Make Bid.png")
bid_button = pygame.image.load("assets/Bid button.png")
menu_background = pygame.image.load("backgrounds/Background_menu.png")
menu_background2 = pygame.image.load("backgrounds/Background_menu2.png")
menu_background3 = pygame.image.load("backgrounds/Background_menu3.png")

view_dice_rect = view_dice_button.get_rect(x=1308, y=714)
cup_player1_rect = cup_.get_rect(x=692, y=464)
cup_player2_rect = cup_.get_rect(x=542, y=317)
cup_player3_rect = cup_.get_rect(x=692, y=166)
cup_player4_rect = cup_.get_rect(x=842, y=317)
cups = [cup_player1_rect, cup_player2_rect, cup_player3_rect, cup_player4_rect]
make_bid_rect = make_bid.get_rect(x=87, y=36)

view_dice_button_clicked = -1
call_liar_button_clicked = -1
running = True
play_again_button_clicked = False
quit_button_clicked = False
lie_called_turn = -1
current_bid = 0
current_bid_face = 1
turn = 0
total_dice = 20
number_of_players = 0
previous_player = 0
winner = 0
events = 0
mode = 0

bid_number = ""
bid_face = ""

background = menu_background

players = [Player(get_dice(5))]


def did_player_lie():
    global players, current_bid, current_bid_face, turn, mode
    count2 = 0
    for player in players:
        if player.lives < 1:
            count2 += 1

    count = 0
    active_players = 0
    for i in players:
        if i.lives > 0:
            active_players += 1

    if mode == "standard":
        for player___ in players:
            for dice in player___.dice:
                if int(dice) == int(current_bid_face):
                    count += 1
    elif mode == "wild":
        for player___ in players:
            for dice in player___.dice:
                if int(dice) == int(current_bid_face) or int(dice) == 1:
                    count += 1

    if count2 == 3:
        for i in range(len(players)):
            if players[i].lives > 0:
                return f"Congratulations Player {i + 1} you won!"
    else:
        if count < current_bid:
            if players[turn % number_of_players].lives > -1:
                return f"Player {(turn % number_of_players) + 1} Did Lie"
            elif players[(turn - 1) % number_of_players].lives > -1:
                return f"Player {((turn - 1) % number_of_players) + 1} Did Lie"
            elif players[(turn - 2) % number_of_players].lives > -1:
                return f"Player {((turn - 2) % number_of_players) + 1} Did Lie"
        else:
            if players[(turn - 1) % number_of_players].lives > -1:
                return f"Player {((turn - 1) % number_of_players) + 1} Did Not Lie"
            elif players[(turn - 2) % number_of_players].lives > -1:
                return f"Player {((turn - 2) % number_of_players) + 1} Did Not Lie"
            elif players[(turn - 3) % number_of_players].lives > -1:
                return f"Player {((turn - 3) % number_of_players) + 1} Did Not Lie"


def standard_mode():
    global mode, background
    mode = "standard"
    standard.hide()
    wild.hide()
    background = menu_background2
    one_bot.show()
    two_bot.show()
    three_bot.show()


def wild_mode():
    global mode, background
    mode = "wild"
    standard.hide()
    wild.hide()
    background = menu_background2
    one_bot.show()
    two_bot.show()
    three_bot.show()


def quit_():
    pygame.quit()


def starting():
    global players
    time.sleep(1)
    for i in range(number_of_players - 1):
        players.append(AI(get_dice(5)))
    for i in range(4 - len(players)):
        player_placeholder = AI(get_dice(0))
        player_placeholder.lives = 0
        players.append(player_placeholder)
    shuffle_dice()
    update_screen()
    start()


def how_many_bots():
    global background
    button2.hide()
    background = menu_background3
    standard.show()
    wild.show()


def one_bots():
    global background, number_of_players, total_dice, background_after_lie_called
    background = background_turn[0]
    background_after_lie_called = pygame.image.load("backgrounds/background for viewing dice when lier called 2 players.png")
    one_bot.hide()
    two_bot.hide()
    three_bot.hide()
    number_of_players = 2
    total_dice = 10
    starting()


def two_bots():
    global background, number_of_players, total_dice, background_after_lie_called
    background = background_turn[0]
    background_after_lie_called = pygame.image.load("backgrounds/background for viewing dice when lier called 3 players.png")
    one_bot.hide()
    two_bot.hide()
    three_bot.hide()
    number_of_players = 3
    total_dice = 15
    starting()


def three_bots():
    global background, number_of_players, total_dice, background_after_lie_called
    background = background_turn[0]
    background_after_lie_called = pygame.image.load("backgrounds/background for viewing dice when lier called.png")
    one_bot.hide()
    two_bot.hide()
    three_bot.hide()
    number_of_players = 4
    total_dice = 20
    starting()


def turn_background(player, liar_called, player_lost_life):
    global background
    if liar_called and player_lost_life == "current player":
        if player == players[1]:
            if players[1].lives > 0:
                background = background_turn[1]
            elif players[2].lives > 0:
                background = background_turn[2]
            elif players[3].lives > 0:
                background = background_turn[3]
            elif players[0].lives > 0:
                background = background_turn[0]
            else:
                background = background_

        if player == players[2]:
            if players[2].lives > 0:
                background = background_turn[2]
            elif players[3].lives > 0:
                background = background_turn[3]
            elif players[0].lives > 0:
                background = background_turn[0]
            else:
                background = background_

        if player == players[3]:
            if players[3].lives > 0:
                background = background_turn[3]
            elif players[0].lives > 0:
                background = background_turn[0]
            else:
                background = background_
    elif liar_called and player_lost_life == "previous player":
        if player == players[1]:
            if players[0].lives > 0:
                background = background_turn[0]
            else:
                background = background_

        if player == players[2]:
            if players[1].lives > 0:
                background = background_turn[1]
            else:
                background = background_turn[2]

        if player == players[3]:
            if players[2].lives > 0:
                background = background_turn[2]
            else:
                background = background_turn[3]
    else:
        if player == players[1]:
            if players[2].lives > 0:
                background = background_turn[2]
            elif players[3].lives > 0:
                background = background_turn[3]
            else:
                background = background_turn[0]

        if player == players[2]:
            if players[3].lives > 0:
                background = background_turn[3]
            elif players[0].lives > 0:
                background = background_turn[0]
            else:
                background = background_turn[1]

        if player == players[3]:
            if players[0].lives > 0:
                background = background_turn[0]
            elif players[1].lives > 0:
                background = background_turn[1]
            else:
                background = background_turn[2]
    update_screen(turn)
    pygame.display.update()


def bot_turn(player):
    global current_bid, turn, previous_player, current_bid_face, background, total_dice, number_of_players
    global lie_called_turn, players, mode
    player2_call_lie = False
    player_that_lost_life = 0
    if player.lives > 0:
        turn_background(player, player2_call_lie, player_that_lost_life)
        player2_bid_number, player2_bid_face, player2_call_lie, turn = player.make_bid(current_bid, turn, total_dice,
                                                                                       current_bid_face, players,
                                                                                       lie_called_turn, mode)
        if player2_call_lie:
            lie_called_turn = turn
            turn, player_that_lost_life = player.call_liar(players, previous_player, current_bid, current_bid_face,
                                                           number_of_players, mode, turn)
            background = background_after_lie_called
            update_screen(turn)
            pygame.display.update()
            for j in range(len(players)):
                if players[j].lives != -1:
                    if players[j].lives == 0:
                        players[j].lives = -1
                    for i in range(len(players[j].dice)):
                        face1 = players[j].dice[i]
                        window.blit(pygame.image.load(f"assets/DICE - {face1}.png"), PLAYERS_POSITIONS[j][i])

            lose_life = my_font.render(did_player_lie(), False, (0, 0, 0))
            text_rect = lose_life.get_rect(center=(775, 400))
            window.blit(lose_life, text_rect)

            pygame.display.update()
            pygame.time.delay(10000)
            turn_background(player, player2_call_lie, player_that_lost_life)
            current_bid = 0
            current_bid_face = 1
            pygame.time.delay(1000)
            for player_ in players:
                if player_.lives > 0:
                    player_.dice = get_dice(player_.lives)
                    player_.refresh()
            pygame.time.delay(1000)
            shuffle_dice()

            turn_background(player, player2_call_lie, player_that_lost_life)
            total_dice -= 1
        else:
            turn += 1
            current_bid = player2_bid_number
            current_bid_face = player2_bid_face
            update_screen(turn)
            pygame.display.update()
            pygame.time.delay(3000)
        previous_player = player
    else:
        turn += 1
        update_screen(turn)
        pygame.display.update()


def start():
    global background, view_dice_button_clicked, turn, current_bid, current_bid_face, previous_player, players
    global total_dice, number_of_players, winner, play_again_button_clicked, quit_button_clicked, events, running
    while running:

        pos = pygame.mouse.get_pos()
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and view_dice_rect.collidepoint(pos):
                if background == background_1:
                    background = background_to_view_dice
                else:
                    background = background_1
                view_dice_button_clicked *= -1
                break

            if event.type == pygame.QUIT:
                running = False
                pygame.quit()

        if turn % number_of_players == 1:
            bot_turn(players[1])

        if turn % number_of_players == 2:
            bot_turn(players[2])

        if turn % number_of_players == 3:
            bot_turn(players[3])

        count = 0
        for player__ in players:
            if player__.lives < 1:
                count += 1
        if count == 3:
            running = False
            winner = True
            play_again_button.show()
            quit_button.show()

        if players[0].lives < 1:
            running = False
            winner = False
            play_again_button.show()
            quit_button.show()

        if winner == 0:
            pass
        elif winner:
            background = pygame.image.load("backgrounds/You win background.png")
            while not play_again_button_clicked and not quit_button_clicked:
                events = pygame.event.get()
                update_screen(turn, events)
                pygame.display.update()
        elif not winner:
            background = pygame.image.load("backgrounds/You Lose background.png")
            while not play_again_button_clicked and not quit_button_clicked:
                events = pygame.event.get()
                update_screen(turn, events)
                pygame.display.update()

        update_screen(turn, events)
        pygame.display.update()


def update_screen(turn=-1, events=None):
    global call_liar_button_clicked, background, number_of_players, current_bid_face, current_bid, players, winner
    window.fill((0, 0, 0))
    window.blit(background, (0, 0))
    if winner == 0 and players[0].lives > 0:
        for i in range(number_of_players):
            if players[i].lives > 0:
                window.blit(cup_, cups[i])

        window.blit(view_dice_button, view_dice_rect)
        text_surface = my_font.render(f'Current bid:', False, (0, 0, 0))
        text_surface2 = my_font2.render(f'{current_bid}x', False, (0, 0, 0))
        window.blit(text_surface, (1360, 0))
        window.blit(text_surface2, (1360, 50))
        window.blit(pygame.image.load(f"assets/DICE - {current_bid_face}.png"), (1450, 50))
    if turn != -1:
        if turn % number_of_players == 0 and players[0].lives > 0:
            dropdown.show()
            textbox.show()
            button.show()
            if current_bid > 0:
                call_liar.show()
    if background == background_to_view_dice:
        for i in range(len(players[0].dice)):
            face = players[0].dice[i]
            window.blit(pygame.image.load(f"assets/DICE - {face}.png"), PLAYER_DICE_POSITION[i])

    if call_liar_button_clicked == 1:
        for j in range(len(players)):
            if players[j].lives != -1:
                if players[j].lives == 0:
                    players[j].lives = -1
                for i in range(len(players[j].dice)):
                    face1 = players[j].dice[i]
                    window.blit(pygame.image.load(f"assets/DICE - {face1}.png"), PLAYERS_POSITIONS[j][i])

        pygame.display.update()
        call_liar_button_clicked *= -1

    if events is not None:
        if turn % number_of_players == 0 and winner == 0:
            window.blit(make_bid, make_bid_rect)
            pygame_widgets.update(events)
        if winner == True or winner == False:
            dropdown.hide()
            textbox.hide()
            button.hide()
            call_liar.hide()
            pygame_widgets.update(events)

    pygame.display.update()


def shuffle_dice():
    for i in range(25):
        cup_player1_rect.x -= MOVE_SPEED
        update_screen()
    for i in range(50):
        cup_player1_rect.x += MOVE_SPEED
        update_screen()
    for i in range(25):
        cup_player1_rect.x -= MOVE_SPEED
        update_screen()

    for i in range(25):
        cup_player3_rect.x += MOVE_SPEED
        update_screen()
    for i in range(50):
        cup_player3_rect.x -= MOVE_SPEED
        update_screen()
    for i in range(25):
        cup_player3_rect.x += MOVE_SPEED
        update_screen()

    for i in range(25):
        cup_player2_rect.y -= MOVE_SPEED
        update_screen()
    for i in range(50):
        cup_player2_rect.y += MOVE_SPEED
        update_screen()
    for i in range(25):
        cup_player2_rect.y -= MOVE_SPEED
        update_screen()

    for i in range(25):
        cup_player4_rect.y += MOVE_SPEED
        update_screen()
    for i in range(50):
        cup_player4_rect.y -= MOVE_SPEED
        update_screen()
    for i in range(25):
        cup_player4_rect.y += MOVE_SPEED
        update_screen()


def get_the_bid():
    global current_bid, current_bid_face, turn, previous_player, players, number_of_players, background
    face = dropdown.getSelected()
    bid = textbox.getText()
    textbox.setText("")
    if bid == "":
        bid = 0
    turn_prev = turn
    current_bid, current_bid_face, turn = players[0].get_bid(bid, face, current_bid, current_bid_face, turn)
    if players[1].lives > 0 and turn_prev != turn:
        background = background_turn[1]
    elif players[2].lives > 0 and turn_prev != turn:
        background = background_turn[2]
    elif players[3].lives > 0 and turn_prev != turn:
        background = background_turn[3]
    update_screen(turn)
    pygame.display.update()
    if turn_prev == turn:
        lose_life = my_font.render("You must bid with a higher quantity of the same face or any quantity but a higher face", False, (255, 255, 0))
        text_rect = lose_life.get_rect(center=(700, 70))
        window.blit(lose_life, text_rect)
    pygame.display.update()
    previous_player = players[0]
    if turn_prev == turn:
        pygame.time.delay(3000)
    pygame.time.delay(3000)


def call_liar():
    global current_bid, current_bid_face, turn, call_liar_button_clicked, total_dice, previous_player, mode
    global background, background_to_view_dice, background_after_lie_called, lie_called_turn, events, running, winner
    lie_called_turn = turn
    if turn == 0:
        turn, player_that_lost_life = players[0].call_liar(players, players[-1], current_bid, current_bid_face, turn,
                                                           number_of_players, mode)
    else:
        turn, player_that_lost_life = players[0].call_liar(players, previous_player, current_bid, current_bid_face,
                                                           turn, number_of_players, mode)
    call_liar_button_clicked *= -1
    if background == background_1 or background == background_to_view_dice:
        background = background_after_lie_called
    else:
        background = background_1

    update_screen(turn)
    pygame.display.update()

    lose_life = my_font.render(did_player_lie(), False, (0, 0, 0))
    text_rect = lose_life.get_rect(center=(775, 400))
    window.blit(lose_life, text_rect)
    pygame.display.update()

    if player_that_lost_life == "previous player":
        if players[3].lives > 0:
            background = background_turn[3]
        else:
            background = background_turn[0]
    elif player_that_lost_life == "current player":
        if players[0].lives > 0:
            background = background_turn[0]
        else:
            running = False
            winner = False
            dropdown.hide()
            textbox.hide()
            button.hide()
            call_liar.hide()
            play_again_button.show()
            quit_button.show()
            background = pygame.image.load("backgrounds/You Lose background.png")
            while not play_again_button_clicked and not quit_button_clicked:
                window.blit(background, (0, 0))
                events = pygame.event.get()
                pygame_widgets.update(events)
                pygame.display.update()

    pygame.time.delay(10000)
    current_bid = 0
    current_bid_face = 1
    for player_ in players:
        if player_.lives > 0:
            player_.dice = get_dice(player_.lives)
            player_.refresh()
    update_screen(turn, events)
    pygame.display.update()
    shuffle_dice()
    update_screen(turn, events)
    pygame.display.update()
    total_dice -= 1
    previous_player = players[0]


def main():
    global view_dice_button_clicked, call_liar_button_clicked, play_again_button_clicked, quit_button_clicked
    global lie_called_turn, current_bid, current_bid_face, turn, total_dice, number_of_players, previous_player, winner
    global bid_number, bid_face, players, background, button2, mode
    one_bot.hide()
    two_bot.hide()
    three_bot.hide()
    textbox.hide()
    dropdown.hide()

    quit_button.hide()
    play_again_button.hide()
    button.hide()
    call_liar.hide()
    button2.show()

    standard.hide()
    wild.hide()

    view_dice_button_clicked = -1
    call_liar_button_clicked = -1
    play_again_button_clicked = False
    quit_button_clicked = False
    lie_called_turn = -1
    current_bid = 0
    current_bid_face = 1
    turn = 0
    total_dice = 20
    number_of_players = 0
    previous_player = 0
    winner = 0
    mode = 0

    bid_number = ""
    bid_face = ""

    background = menu_background

    players = [Player(get_dice(5))]

    running2 = True
    while running2:
        window.blit(background, (0, 0))
        events = pygame.event.get()
        pygame_widgets.update(events)
        for event in events:
            if event.type == pygame.QUIT:
                running2 = False
        pygame.display.update()


button = Button(window, 187, 288, 142, 25, image=bid_button, onClick=get_the_bid)
call_liar = Button(window, 1351, 650, 142, 25, image=call_lier_button, onClick=call_liar)
play_again_button = Button(window, 554, 700, 142, 25, image=pygame.image.load("assets/play again button.png"),
                           onClick=main)
quit_button = Button(window, 854, 700, 142, 25, image=pygame.image.load("assets/Quit button.png"), onClick=quit_)

dropdown = Dropdown(window, 302, 176, 80, 80, name='Select face.', choices=["1", "2", "3", "4", "5", "6"],
                    borderRadius=3, colour=pygame.Color("gray"), values=[1, 2, 3, 4, 5, 6], direction='down',
                    textHAlign='centre')
textbox = TextBox(window, 121, 176, 80, 80, fontSize=50, borderColour=(144, 144, 144), textColour=(0, 0, 0),
                  radius=10, borderThickness=5)
button2 = Button(window, 475, 325, 600, 150, text="Play", fontSize=150, inactiveColour=(0, 126, 0),
                 hoverColour=(0, 150, 0), pressedColour=(0, 100, 0), textColour=(255, 255, 255),
                 onRelease=how_many_bots)
one_bot = Button(window, 475, 250, 600, 100, text="One (Easy)", fontSize=100, inactiveColour=(0, 126, 0),
                 hoverColour=(0, 150, 0), pressedColour=(0, 100, 0), textColour=(255, 255, 255), onRelease=one_bots)
two_bot = Button(window, 475, 400, 600, 100, text="Two (Medium)", fontSize=100, inactiveColour=(0, 126, 0),
                 hoverColour=(0, 150, 0), pressedColour=(0, 100, 0), textColour=(255, 255, 255), onRelease=two_bots)
three_bot = Button(window, 475, 550, 600, 100, text="Three (Hard)", fontSize=100, inactiveColour=(0, 126, 0),
                   hoverColour=(0, 150, 0), pressedColour=(0, 100, 0), textColour=(255, 255, 255), onRelease=three_bots)

standard = Button(window, 475, 400, 600, 100, text="Standard", fontSize=100, inactiveColour=(0, 126, 0),
                  hoverColour=(0, 150, 0), pressedColour=(0, 100, 0), textColour=(255, 255, 255),
                  onRelease=standard_mode)
wild = Button(window, 475, 550, 600, 100, text="Wild", fontSize=100, inactiveColour=(0, 126, 0),
              hoverColour=(0, 150, 0), pressedColour=(0, 100, 0), textColour=(255, 255, 255), onRelease=wild_mode)

main()
pygame.quit()

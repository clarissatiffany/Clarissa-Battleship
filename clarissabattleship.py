#Clarissa Tiffany Budianto 11-1
import curses
import random
import time

rows = 8
colmn = 8
letters = "abcdefgh"
boats = [2, 3, 3, 4]
maxguess = 15
def thiscoor(coor):
    col = letters.index(coor[0].lower())
    row = int(coor[1]) - 1
    return row, col

def canplace(board, r, c, length, direc):
    ay = c + length > colmn
    az = r + length > rows
    if (direc == "h"):
        if (ay):
            return False
        return all(board[r][c+i] == "." for i in range(length))
    else:
        if (az):
            return False
        return all(board[r+i][c] == "." for i in range(length))

def placing(board, length, r, c, direc, shipsh):
    if (direc == "h"):
        for i in range(length):
            board[r][c+i] = shipsh
    else:
        for i in range(length):
            board[r+i][c] = shipsh

def botplacing(board):
    shipsh = 1
    for length in boats:
        placed = False
        while not placed:
            r = random.randint(0, rows - 1)
            c = random.randint(0, colmn - 1)
            direc = random.choice(["h", "v"])
            if canplace(board, r, c, length, direc):
                placing(board, length, r, c, direc, shipsh)
                placed = True
        shipsh += 1

def showbrd(std, board, reveal=False):
    std.addstr("    ")
    for letter in letters:
        std.addstr(f" {letter.upper()} ")
    std.addstr("\n")

    for r in range(rows):
        std.addstr(f"{r+1}  ")
        for c in range(colmn):
            v = board[r][c]
            if (v == "H"):
                std.addstr("[X]", curses.color_pair(5) | curses.A_BOLD)
            elif (v == "M"):
                std.addstr("[o]", curses.color_pair(3))
            elif isinstance(v, int) and reveal:
                std.addstr("[■]", curses.color_pair(6))
            else:
                std.addstr("[ ]", curses.color_pair(1))
        std.addstr("\n")
def bomb_effect(std):
    bomb = [
        "       _.-^^---....,,--",
        "   _--                  --_",
        "  <        💣 BOOM!        >",
        "   `--._                _.--'",
        "        ```^^~----~^^```"
    ]
    std.clear()
    std.attron(curses.color_pair(5) | curses.A_BOLD)
    for line in bomb:
        std.addstr(line + "\n")
    std.attroff(curses.color_pair(5) | curses.A_BOLD)
    std.refresh()
    time.sleep(2)  
def shiploc(stdscr, board, pname):
    shipsh = 1
    for length in boats:
        while True:
            stdscr.clear()
            stdscr.addstr(f"{pname}, Time to hide your ship, pick a spot! (length {length})\n")
            stdscr.addstr("Format: a3 h    (column row direction)\n")
            stdscr.addstr("Direction: h = horizontal, v = vertical\n\n")
            showbrd(stdscr, board, reveal=True)
            stdscr.addstr("\nLaunch: ")
            inp = stdscr.getstr().decode().strip().split()
            if len(inp) != 2:
                continue
            try:
                coord = inp[0]
                direc = inp[1]
                r, c = thiscoor(coord)
                if canplace(board, r, c, length, direc):
                    placing(board, length, r, c, direc, shipsh)
                    break
            except:
                pass
        shipsh += 1
def playg(std):
    curses.curs_set(0)
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_BLUE, -1)
    curses.init_pair(3, curses.COLOR_YELLOW, -1)
    curses.init_pair(5, curses.COLOR_MAGENTA, -1)
    curses.init_pair(6, curses.COLOR_MAGENTA, -1)
    curses.echo()
    std.clear()
    std.addstr("Let's Play Battleship Game! :>\n")
    std.addstr("1 = Two players\n")
    std.addstr("2 = Play vs Bot\n")
    std.addstr("Pick your battle mode!: ")
    mode = std.getstr().decode().strip()
    p1 = [["." for _ in range(colmn)] for _ in range(rows)]
    p2 = [["." for _ in range(colmn)] for _ in range(rows)]
    shiploc(std, p1, "Player 1")
    if (mode == "1"):
        shiploc(std, p2, "Player 2")
    else:
        botplacing(p2)
    p1sunk = p2sunk = 0
    p1used = p2used = 0
    turn = 1
    while ((p1used < maxguess) or (p2used < maxguess)):
        std.clear()
        std.addstr(f"Chances Player {turn}\n\n")
        if ((turn == 1) and (p1used >= maxguess)):
            turn = 2
            continue
        if ((turn == 2) and (p2used >= maxguess)):
            turn = 1
            continue
        rival = p2 if turn == 1 else p1
        showbrd(std, rival, reveal=False)
        std.addstr("\nBombs left: ")
        std.addstr(str(maxguess - (p1used if turn == 1 else p2used)) + "\n")
        std.addstr("Choose where to strike! (a3): ")
        if ((mode == "2") and (turn == 2)):
            r = random.randint(0, rows - 1)
            c = random.randint(0, colmn - 1)
            coor = letters[c] + str(r + 1)
        else:
            coor = std.getstr().decode().strip()
        try:
            r, c = thiscoor(coor)
        except:
            continue
        tile = rival[r][c]
        if tile in ("H", "M"):
            continue
        if isinstance(tile, int):
            rival[r][c] = "H"
            bomb_effect(std)
            if turn == 1:
                p1sunk += 1
            else:
                p2sunk += 1
        else:
            rival[r][c] = "M"
            std.clear()
            std.addstr("MISS\n", curses.color_pair(3))
            std.refresh()
            time.sleep(0.7)
        if turn == 1:
            p1used += 1
            turn = 2
        else:
            p2used += 1
            turn = 1
    std.clear()
    std.addstr("MATCH FINISHED!\n\n")
    std.addstr(f"Player 1 knocked out: {p1sunk}\n")
    std.addstr(f"Player 2 knocked out: {p2sunk}\n")
    oz = p1sunk > p2sunk
    oy = p2sunk > p1sunk
    if (oz):
        std.addstr("\nChampion: Player 1, CONGRATS PLAYER 1!, AWESOME JOB! :D\n")
    elif (oy):
        std.addstr("\nChampion: Player 2, CONGRATS PLAYER 2!, WELL PLAYED! :D\n")
    else:
        std.addstr("\nIT'S A TIE! :>\n")
    std.addstr("\nHit any key to quit!")
    std.getch()
def main():
    curses.wrapper(playg)
if __name__ == "__main__":
    main()
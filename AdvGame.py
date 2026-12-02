# File: AdvGame.py
# 

from AdvRoom import AdvRoom
from tokenscanner import TokenScanner
from AdvObject import AdvObject

# Through the Looking Glass 
# Credits
# Mirror, Mirror: https://roleplay-geek.blogspot.com/2013/05/the-droste-effect-has-anyone-used-it-in.html
# Tabula Recta: https://atarixgb.github.io/personal-webpage/demo-cipher.html 

# Spoiler/walkthrough of my game: Inspired by my ongoing read of Godel, Escher, Bach: An Eternal Golden Braid by Douglas Hofstadter (specifically, M.C. Escher's famous 
# piece Print Gallery, also known as Prentententoonstelling). We are in a regular Adventure game with the additions of characters and a special looking glass in 
# which the player must enter to navigate a puzzling mirrored world. When studying for the upcoming final and reviewinng old problems, I had the idea of adding an
# encryption problem like #3 on the midterm. One of the bigger tasks the player faces is the decryption of a keyword. Staying on theme with our 
# Alan-Turing-esque game, I also wanted to add a simpler halting machine problem (shoutout Phil150 Math. Logic). There live two worlds seperated by the looking
# glass (credits to the blog linked above for this idea--Mirror, Mirror). The user, when placed into the other world, is directed into a stranger but familiar environment 
# (similar to Coraline / Alice in Wonderland) and must find the password to get back home. There are a few other references sprinkled in, which I hope you'll enjoy! 

# The code for this is not more sophisticated than Adventure's by any means but does include the following additional extensions: 
# * The object contains text descriptions (command is READ)
# * A command that checks whether the word is "doris". If true, the game moves the player to the ending (SAY)
# * Moves the player to the hallway (TOUCH MIRROR)
# * Door names will be printed (scrambled or unscrambled) and checked if they're in the player's inventory
# * You may also ADMIRE, PET, or PUT ON something if appropriate 

# I tried to label all new code with contest. All commands to win: TOUCH MIRROR, TAKE CHART, READ CHALKBOARD, READ TAPE1, 
# READ CHART, PUT ON SNEAKERS, SAY DORIS

# Constants
HELP_TEXT = [
    "Welcome to Through the Looking Glass!",
    "In the current climate of the world, it is important more than ever to"
    "trust your intuition for that will lead you to the truth. In this world, "
    "certain technologies are capable of dismantling all that we have built. "
    "You may see things that are or aren't real, but you must continue to tranverse "
    "and unlock the secrets of the universe.",
    "",
    "Much of the following vocabulary describes places and is used to move you through the world.",
    "To move, try words like EAST, WEST, NORTH, SOUTH. You can leave rooms by traveling the direction"
    "opposite to the one you came from. I also know about a number of objects hidden within the rooms "
    "which you can TAKE or DROP. To see what objects you're carrying, say INVENTORY.",
    "To reprint the detailed description of where you are, say LOOK. "
    "Many of the most important objects require you to READ them, such as boards or tapes."
    "You may also ADMIRE, PET or PUT ON certain objects as well!",
    "If you want to end your adventure, say QUIT."
]
READABLE_DOORS = "EAST - Chart Room, NORTH - Chalkboard Room, WEST - Tape Room"
SCRAMBLED_DOORS = "Above the doors: EAST - Fkduw Urrp, NORTH - Fkdonerdug Urrp, WEST - Wdsh Urrp"
class AdvGame:

    def __init__(self, prefix):
        """Reads the game data from files with the specified prefix."""
        # This function's use comes from the fact it runs once. So, I use the helper functions from
        # AdvRoom and AdvObject to store data from files into their respective dictionaries (except 
        # inventory, which is a list) We use these dicts and lists later in the run program. 
        try:
            with open(prefix + "Objects.txt") as f:
                self._objects = AdvGame.readObjects(f)
        except FileNotFoundError:
            self._objects = { }
        with open(prefix + "Rooms.txt") as f:
            self._rooms = AdvGame.readCourse(f)
        self._playerInv = []
        self._wearingShoes = False # contest. The player is not initially wearing shoes
        try: 
            with open(prefix + "Synonyms.txt") as f:
                self._syn = { }
                while True:
                    line = f.readline().rstrip()
                    if line == "": break
                    equal = line.find("=")
                    if equal == -1:
                        raise ValueError("Missing equal sign in " + line)
                    abrev = line[:equal].strip().upper()
                    syn = line[equal + 1:].strip()
                    self._syn[abrev] = syn
        except FileNotFoundError: 
            self._syn = { }

    def run(self): 
        """Steps through the rooms / locations in this course."""
        switch = False
        current = "START"

        # This will iterate through the obj dict and place each object into their respective rooms
        # if the item isn't supposed to be on the player. If it is, then we add it to the inv. 

        for name in self._objects:
            roomForObj = self._objects[name].getInitialLocation() 
            if roomForObj != "PLAYER":
                roomForObj = self.getRoom(roomForObj)
                roomForObj.addObject(name)
            elif roomForObj == "PLAYER":
                self._playerInv.append(name)
        
        while current != "EXIT":
            room = self.getRoom(current)

            # Here, we are implementing MS 2, in which we check to see if the room has been
            # visited before to decide whether to print the longdesc or the shortdesc. We then set it
            # to True, so it fulfills the if statement for shortdesc next time. We also implement a part
            # of MS 3, in which we turn a switch to make sure this only prints when we arrive in a room,
            # not after every token.
            
            # This now also includes a part of MS 8 where we do a force check first. So, if the room has a
            # usable FORCED passage, we print its long desc and move straight to that room without
            # asking for input. We don't mark it as visited, so its message always prints in full.

            if switch == False: 
                forced = self.getForcedRoom(room, "FORCED")
                if forced != None: 
                    for line in room.getLongDescription():
                        print(line)
                    current = forced
                    continue
                if not room.hasBeenVisited():
                    for line in room.getLongDescription():
                        print(line)
                    room.setVisited(True) 
                    
                else:
                    print(room.getShortDescription()) 
                self.printDoorNames(room) #prints door names, contest. 
                switch = True
                for name in room.getContents():
                    print("There is " + self._objects[name].getDescription() + " here.")

            # MS 3 where we implement the token scanner that scans for these
            # three action words from the input/direction. When it does scan works, 
            # it checks each if any equal QUIT, LOOK, HELP or if it is a direction 

            direction = input("> ").strip().upper()

            scanner = TokenScanner(direction)
            scanner.ignoreWhitespace() 
            if scanner.hasMoreTokens() == False:
                continue

            else:
                token = scanner.nextToken()

            # MS 6. For this MS, we've just added a dictionary of synonyms in case any of the tokens
            # scanned read n, s, etc. This way, it will return the proper synonym for direction or object
                
                if token in self._syn:
                    token = self._syn[token]
                     

                if token == "QUIT": 
                    return

                elif token == "HELP":
                    for line in HELP_TEXT:
                        print(line)

                elif token == "LOOK":
                    for line in room.getLongDescription():
                        print(line)
                    self.printDoorNames(room) # contest 

                # MS 5 where we've added the TAKE, DROP, and INVENTORY command. The program will scan the object that is the next token.
                # TAKE and DROP are the same except they add/remove to the inventory. Inventory takes all the items from playerInv and
                # lists them. I've added the cases in which the prompt is not valid to these three.

                elif token == "TAKE": 
                    nameObject = scanner.nextToken() 
                    if nameObject in self._syn:
                        nameObject = self._syn[nameObject]
                    if nameObject == "": 
                        print("You must specify what to take.")
                    elif room.containsObject(nameObject):
                        room.removeObject(nameObject)
                        self._playerInv.append(nameObject)
                        print("Taken.")
                    else:
                        print("I do not see that here.") 

                elif token == "DROP": 
                    nameObject = scanner.nextToken()
                    if nameObject in self._syn:
                        nameObject = self._syn[nameObject] 
                    if nameObject == "": 
                        print("You must specify what to drop.")
                    elif nameObject in self._playerInv:
                        room.addObject(nameObject)
                        self._playerInv.remove(nameObject)
                        print("Dropped.")
                    elif nameObject in self._objects:
                        print("You are not holding " + self._objects[nameObject].getDescription() + ".")  
                    else: print("I don't know what that is.")

                elif token == "INVENTORY":
                    if len(self._playerInv) == 0: 
                        print("You are empty-handed")
                    else: 
                        print("You are carrying:")
                        for nameObject in self._playerInv: 
                            description = self._objects[nameObject].getDescription()
                            print("+ " + description)  
                
                 # contest. The rest of the elif statements are new commands. 
                elif token == "READ":
                    nameObject = scanner.nextToken()
                    if nameObject in self._syn:
                        nameObject = self._syn[nameObject]
                    if nameObject == "":
                        print("You have to specify what to read.")
                    elif room.containsObject(nameObject) or nameObject in self._playerInv:
                        for line in self._objects[nameObject].getLongDescription():
                            print(line)
                            # contest--prints the tabula recta. Thank you, Ben.
                        if nameObject == "CHART":                 
                            row = "abcdefghijklmnopqrstuvwxyz"     
                            for i in range(26):                    
                                print(" ".join(row))               
                                row = row[1:] + row[0]            
                    else:
                        print("That does not appear to be here!")

                elif token == "SAY":
                    word = scanner.nextToken()
                    if room.getName() == "Hallway" and word == "DORIS":
                        current = "ThroughMirror"
                        switch = False
                    else:
                        print("It seems like nothing happened...")
            
                # To increase playability, the cat can give two hints in the case the player is struggling
                elif token == "PET":
                    if room.getName() == "ChalkboardRoom":
                        print("Pumpkin opens one eye. To your surprise, he speaks.")
                        if "CHART" not in self._playerInv:
                            print('"You cannot read those doors without the chart. It is waiting to the east."')
                        else:
                            print('"The first tape knows the keyword, if you follow its rules until it stops.')
                            print('After the keyword runs out, the key is made of the letters you decode."')
                    else:
                        print("There's nothing to pet here.")

                elif token == "ADMIRE":
                    if room.getName() == "ChartRoom":
                        print("You admire the autumn courtyard. It fills you with peace and contentment.")
                    else:
                        print("There's nothing to admire here.")
    
                elif token == "PUT" or token == "WEAR":
                    word = scanner.nextToken()
                    if word == "ON":
                        word = scanner.nextToken()
                    if word in ("SNEAKERS", "SHOES") and room.getName() == "TapeRoom":
                        if self._wearingShoes:
                            print("You're already wearing them.")
                        else:
                            self._wearingShoes = True # player is wearing sneakers 
                            print("You lace up the Matcha Green Nikes. You look almost as stylish as Jerry Cain.")
                    else:
                        print("Unfortunately, you can't put that on.")

                # Added the condition to check each passage in the room.
                # If one passage has the direction the player typed, the door exists
                # but is locked, so the game prints a message regarding the shoes
                else: 
                    next = self.getForcedRoom(room, token) 
                    if next == None: 
                        doorExists = False
                        for passage in room.getPassages():
                            if passage[0] == token:
                                doorExists = True
                        if doorExists:
                            print("You can't go that way without the right shoes.")
                        else:
                            print("I don't know how to apply that word here")
                    else: 
                        current = next
                        switch = False

                # MS 7 and 8 rely on the last else and the top of the loop, where we implement the locked
                # passages. Each room's passages are now a list of (direction, room, key) tuples. The helper
                # function created for MS 7 is below (it was moved from run to be a helper to make MS 8
                # cleaner). It returns the first passage that matches the word and whose key is None or in
                # the inventory. If next doesn't = None, we move to that room, and since the switch =
                # false, its description prints at the top of the loop.

                # In the case the user types a word that's not a syn, direction or prompt, then the program
                # will tell the user it doesn't recognize that word

    @staticmethod
    def readCourse(f):
        """Reads the entire course from the data file f and returns dictionary of rooms"""
        rooms = { }
        while True:
            room = AdvRoom.readRoom(f)
            if room is None: break
            if len(rooms) == 0:
                rooms["START"] = room
            name = room.getName()
            rooms[name] = room
        return rooms 

    def getRoom(self, name):
        """returns the room from the dicionary"""
        return self._rooms[name]

    @staticmethod
    def readObjects(f):
        """this adds the object from the object file to a dictionary """
        objectDict = { }
        while True:
            object1 = AdvObject.readObject(f)
            if object1 is None: break
            name = object1.getName()
            objectDict[name] = object1
        return objectDict

    def getObject(self, name):
        """gets the object from the obj dictionary """
        return self._objects[name]

    def printDoorNames(self, room): # Contest 
        #prints the hallway door names, readable only if the player has the chart.
        if room.getName() == "Hallway":
            if "CHART" in self._playerInv:
                print(READABLE_DOORS)
            else:
                print(SCRAMBLED_DOORS)

    def getForcedRoom(self, room, forced):
    # MS 8, where we took the loop created within run and then turned it into a helper 
    # this will now help decide where the player should go (next). I made it a helper because I use
    # it twice. First, when the player types a direction and when the player just arrived in a room
        next = None
        for tuple1 in room.getPassages(): 
            direction = tuple1[0]
            haveKey = tuple1[2]
            if direction == forced: 
                # contest. Added the condition to check if the player has sneakers on to enter through 
                if haveKey == None or haveKey in self._playerInv or (haveKey == "SNEAKERS" and self._wearingShoes): 
                    next = tuple1[1]

                    break
        return next

    # python3 Adventure.py
# Constants

MARKER = "-----"
# The goal with this function is to read the data for one room and break 
class AdvRoom:

    def __init__(self, name, shortdesc, longdesc, passages):
        """Creates a new room with the specified attributes."""
        self._name = name 
        self._shortdesc = shortdesc 
        self._longdesc = longdesc
        self._passages = passages
        self._visited = False
        self._list = [ ]              

    def getName(self):
        """Returns the name of this room.."""
        return self._name

    def getShortDescription(self):
        """Returns a one-line short description of this room.."""
        return self._shortdesc

    def getLongDescription(self):
        """Returns the list of lines describing this room."""
        return self._longdesc

    def getPassages(self):
        """Returns the name of the destination room
        after applying verb."""
        return self._passages
    
    def setVisited(self, boolean):
        self._visited = boolean

    def hasBeenVisited(self):
    # Returns true if this room has been visited and false if not 
        return self._visited 
    
    def addObject(self, name):
       # Adds object to list 
        self._list.append(name)

    def removeObject(self, name):
        # Removes object from list 
        self._list.remove(name)

    def containsObject(self, name):
        # Returns true if object is in list  
        if name in self._list:
            return True
        else:
            return False

    def getContents(self):
        # Returns list of objects in a room 
        listCopy = list(self._list)
        return listCopy

    @staticmethod
    def readRoom(f):
        """Reads a room from the data file."""
        name = f.readline().rstrip() 
        if name == "": 
            return None 
        longdesc = [ ]

        shortdesc = f.readline().rstrip() 

        while True: 
            line = f.readline().rstrip()
            if line == MARKER: break
            longdesc.append(line)
        passages = [ ]

        while True:
            line = f.readline().rstrip()
            if line == "": break
            colon = line.find(":")
            if colon == -1:
                raise ValueError("Missing colon in " + line)
            passage = line[:colon].strip().upper()
            next1 = line[colon + 1:].strip()

            if next1.find("/") != -1: 
                index = next1.find("/")
                room = next1[:index]
                key = next1[index + 1:]
            else:
                room = next1
                key = None 
            
            passages.append((passage, room, key))


        return AdvRoom(name, shortdesc, longdesc, passages)
MARKER = "-----"

class AdvObject:

    def __init__(self, name, description, location, longdesc):
        """Creates an AdvObject from the specified properties."""
        self._name = name
        self._description = description
        self._location = location
        self._longdesc = longdesc

    def getName(self):
        """Returns the name of this object."""
        return self._name

    def getDescription(self):
        """Returns the description of this object."""
        return self._description

    def getInitialLocation(self):
        """Returns the initial location of this object."""
        return self._location

    def getLongDescription(self):
        """Returns the list of lines shown by READ."""
        return self._longdesc

    @staticmethod
    def readObject(f):
        """Reads and returns the next object from the file."""
        name = f.readline().rstrip()
        if name == "":
            return None
        description = f.readline().rstrip()
        longdesc = [ ]
        while True:
            raw = f.readline()
            if raw == "":
                raise ValueError("Missing " + MARKER + " in object " + name)
            line = raw.rstrip()
            if line == MARKER: break
            longdesc.append(line)
        location = f.readline().rstrip()
        f.readline()
        return AdvObject(name, description, location, longdesc)

# This file contains all the objects used in the game
import pygame
import random

class Sprite:
    def __init__(self, x, y, image):
        # image can be a tuple, a premade pygame.Surface, or a file path
        self.__x = x
        self.__y = y
        self.__path = image
        if isinstance(image, tuple):
            # tuple should be the width and length of the pygame Surface
            # Originally this was supposed to be another constructor, but apparently python doesn't do that
            self.__image = pygame.Surface(image)
            self.__image.fill("white")
        elif isinstance(image, pygame.Surface):
            self.__image = image
        else:
            self.__image = pygame.image.load(image)
        self.__rect = self.__image.get_rect(center = (x, y))
        self.__visible = False
    def reset(self):
        self.__image = 0 # apparently this helps with resetting?
        self.__image = pygame.image.load(self.__path)
    def collidePoint(self, point):
        return self.__rect.collidepoint(point)
    def getImage(self):
        return self.__image
    def move(self, x, y):
        self.__rect.x += x
        self.__rect.y += y
    def getRect(self):
        return self.__rect
    def isVisible(self):
        return self.__visible
    def setVisible(self, bool):
    # bool = true means the sprite is visible, false means not visible
        self.__visible = bool
    def display(self, screen):
        screen.blit(self.__image, self.__rect)

class Doll:
    def __init__(self, startRoom, flashTime = 3):
        #flashTime is how many times the doll needs to be flashed to go away
        self._camImage  = None # the sprite of the doll in the cams
        self._flashTime = flashTime
        self._currFlash = 0
        self._startRoom = startRoom # the room the doll starts in
        self._end = [] #list of jump scare images
        self._audioDoll = False # checks if it reacts to audio
    def addEnd(self, end): # sets the image for the jumpscare
        # end is the file path in str
        self._end.append(pygame.image.load(end))
    def addImage(self, sprite):
        #originally there were going to be different sprites for each room, but that was too much work
        #adds the sprite of the dolls to be used in the cameras
        self._camImage = (sprite)
    def getImage(self):
        return self._camImage
    def getStartRoom(self):
        return self._startRoom
    def flash(self):
        # called when flashlight is shone on doll in hallway
        # returns True is the doll is scared away
        self._currFlash +=1
        if (self._currFlash >= self._flashTime):
            self._currFlash = 0
            return True
        return False
    def getEnd(self):
        return self._end[0]
    def findRoom(self, currRoom, playerRoom, nextRoom):
        if currRoom == playerRoom:
            return nextRoom
        for room in currRoom.getAdjRooms():
            self.findRoom(room, playerRoom, nextRoom)


    def isAudioDoll(self):
        return self._audioDoll

class AudioDoll(Doll):
    def __init__(self, startRoom):
        super().__init__(startRoom)
        self._audioDoll = True
    def flash(self):
        return

class Room:
    __static = pygame.image.load("No cam.jpg")
    def __init__(self):
        self._adjacentRooms = []# rooms adjacent on the generated map
        self._occupants = []# dolls in the room
        self._visited = False#used for map generating
        self._display = None # cameraImage
        self._nextRoom = None# the room that brings the doll closer to the player
        # this attribute is only used for the map generation process
    def clear(self): #resets the room's attributes
        self._adjacentRooms = []
        self._occupants = []
        self._visited = False
        self._nextRoom = None
    def getOccupants(self):
        return self._occupants
    def addOccupant(self, doll):
        self._occupants.append(doll)

    def removeOccupant(self, index):
        self._occupants.pop(index)
    def setNextRoom(self, room):
        self._nextRoom = room
    def getNextRoom(self):
        return self._nextRoom
    def setDisplay(self, display):
        self._display = display
    def getDisplay(self):
        return self._display
    def isVisited(self):
        return self._visited
    def setVisited(self, bool):
        self._visited = bool
    def addAdjRoom(self, room):
        self._adjacentRooms.append(room)
    def getAdjRooms(self):
        return self._adjacentRooms
    def moveDoll(self, doll):
        """i = 0
        while i<len(self._occupants):
            doll = self._occupants[i]
            move = random.randint(0, 1)
            #if doll.canMove(time):
            if move == 1:
                random.shuffle(self._adjacentRooms)
                moveRoom = self._adjacentRooms[0]
                moveRoom.addDoll(doll)
                self._occupants.pop(i)
                #if the doll is able to move, it moves to a random adjacent room
            else:
                i+=1"""
        #Moves a specific doll inside the room
        random.shuffle(self._adjacentRooms)
        moveRoom = self._adjacentRooms[0]
        moveRoom.addDoll(doll)
        self._occupants.remove(doll)
    def playAudio(self):
        # is audio is played, check the surrounding rooms for the audio doll and move in into the current room
        dollFound = False
        for room in self._adjacentRooms:
            if (dollFound):
                break
            for i in range(len(room.getDolls())):
                doll = room.getDolls()[i]
                if doll.isAudioDoll():
                    self.addOccupant(doll)
                    room.removeOccupant(i)
                    dollFound = True
                    return True
                    # this works because there will only every be one audio doll in every game
        return False
    def addDoll(self, occ):
        self._occupants.append(occ)
    def getDolls(self):
        return self._occupants
    def display(self, screen):
        screen.blit(Room.__static, (150, 225))
        return

class CamRoom(Room):
    def __init__(self, img):
        super().__init__()
        self.__roomImg = pygame.image.load(img)
        self.__visible = False
    def isVisible(self):
        return self.__visible
    def setVisible(self, bool):
        #bool represents a boolean, True = visible, False = invisible
        self.__visible = bool
    def display(self, screen):
        screen.blit(self.__roomImg, (0, 25))
        for doll in self._occupants:
            doll.getImage().display(screen)
class Hall:
    def __init__(self, surface, rect):
        self.__dimensions = surface
        self.__surface = pygame.Surface(surface,pygame.SRCALPHA, 32)
        self.__surface.convert_alpha()
        self.__rect = self.__surface.get_rect(midbottom = (rect[0], rect[1]))
        self.__clickRect = self.__surface.get_rect(midbottom = (rect[0]-360, rect[1]))
        #for some reason, there was a discrepency between where the hall displayed
        # and where is was in reality so having two rects was my solution
        self.__occupant = None
    def add(self, occ):
        self.__occupant = occ
        image = pygame.transform.scale(self.__occupant.getImage().getImage(), self.__dimensions)
        self.__surface.blit(image, image.get_rect(center = (self.__dimensions[0]/2,self.__dimensions[1]/2)))
    def remove(self):
        # removes the occupant
        self.__surface = pygame.Surface(self.__dimensions, pygame.SRCALPHA, 32)
        self.__occupant = None
    def move(self, num):
        self.__rect.x += num
    def getSurf(self):
        return self.__surface
    def getRect(self):
        return self.__rect
    def getClickRect(self):
        return self.__clickRect
    def getOccupant(self):
        return self.__occupant
    def isEmpty(self):
        if self.__occupant == None:
            return True
        return False


class Map:
    def __init__(self, rooms, node):
        self.__parentNode = node # parent Node will be the main room
        self.__parentNode.setVisited(True)
        self.__display = []
        self.__rooms = rooms
        self.__queue = [] #used for map generating
        self.__visibleRoom = None
        self.__fullAdjList = {0:[1,2, 4],1:[0, 3], 2:[0, 5], 3: [1, 4, 6], 4:[0, 3, 5, 7], 5: [2, 4, 8],
                              6: [3, 7, 9], 7:[4, 6, 8, 9], 8:[9, 5, 7, 9], 9:[6, 7, 8] }
        self.__tup = (1050, 400)
        length = 210
        width = 280
        self.__map = pygame.Surface((length, width),pygame.SRCALPHA, 32)
        self.__map = self.__map.convert_alpha()
        self.__hall = [Hall((200, 340), (275, 600)), Hall((180, 300), (1000, 480)), Hall((180, 330), (1750, 530))]#the locations of the halls in the main room
    def moveDolls(self):
        if len(self.__rooms[0].getOccupants()) != 0:
            # if hallways have a doll when this method is called, the player dies and gets jumpscared
            return self.__rooms[0].getOccupants()[0].getEnd() #returns the jumpscare image
        for room in self.__rooms[1:]: #runs through
            i = 0
            while i < len(room.getOccupants()):
                doll = room.getOccupants()[i]
                move = random.randint(0, 1) #dolls can move 50% of the time
                # if doll.canMove(time):
                if move == 1:
                    if doll.isAudioDoll():
                        moveRoom = room.getNextRoom()
                        # the audio doll always moves toward the player
                    else:
                        randI = random.randint(0, len(room.getAdjRooms())-1)
                        moveRoom = room.getAdjRooms()[randI]
                        #Choose a random adjacent room
                    if moveRoom == self.__rooms[0]:
                        # if the room the doll is moving into in the main one,
                        #check add it to a hallway
                        if room == self.__rooms[1] and self.__hall[2].isEmpty():
                            self.__hall[2].add(doll)
                        elif room == self.__rooms[4] and self.__hall[1].isEmpty():
                            self.__hall[1].add(doll)
                        elif room == self.__rooms[2] and self.__hall[0].isEmpty():
                            self.__hall[0].add(doll)
                        else:
                            continue
                    moveRoom.addOccupant(doll)
                    room.getOccupants().pop(i)
                    # if the doll is able to move, it moves to a random adjacent room
                else:
                    i += 1
    def playAudio(self, cam):
        #If the Audio doll was in the main room, remove it from the hallways as well
        if cam.playAudio():
            if cam == self.__rooms[1]:
                self.__hall[2].remove()
            elif cam == self.__rooms[4]:
                self.__hall[1].remove()
            elif cam == self.__rooms[2]:
                self.__hall[0].remove()
    def checkRoomsConnected(self): #Checks if all the rooms are connected to each other
        for room in self.__rooms[1:]:
            if room.getNextRoom() == None:
                return False
        return True
    def flashRoom(self, mousePos): #Flashs the hallways and moves doll if needed
        for hall in self.__hall:
            if hall.getClickRect().collidepoint(mousePos) and not hall.isEmpty():
                if hall.getOccupant().flash():
                    self.__rooms[0].moveDoll(hall.getOccupant())
                    hall.remove()
    def mainRoom(self, surf): #displays the halls
        for hall in self.__hall:
            #if hall.getOccupant() != None:
                surf.blit(hall.getSurf(), (hall.getRect()[0], hall.getRect()[1]))
    def moveHall(self, num):
        # scrolls the room
        for hall in self.__hall:
            hall.move(num)
    def shuffleRoom(self):
        # shuffles the rooms apart from the first one
        copy = self.__rooms[1:]
        random.shuffle(copy)
        self.__rooms[1:] = copy
    def findPlayer(self, currRoom):
        #runs a breath first search algorithm with a queue
        #sets the nextRoom for every room
        for adjRoom in currRoom.getAdjRooms():
            if not adjRoom.isVisited():
                adjRoom.setNextRoom(currRoom)
                adjRoom.setVisited(True)
                self.__queue.append(adjRoom)
        if len(self.__queue) == 0:
            return
        self.findPlayer(self.__queue.pop(0))
    def clearAdjacentRooms(self):
        for room in self.__rooms[1:]:
            room.clear()
    def getRandomMap(self):
        #generates a random map
        self.shuffleRoom()
        # the main room is always adjacent to the top, left and right rooms
        self.__rooms[0].addAdjRoom(self.__rooms[1])
        self.__rooms[1].addAdjRoom(self.__rooms[0])
        self.__rooms[0].addAdjRoom(self.__rooms[2])
        self.__rooms[2].addAdjRoom(self.__rooms[0])
        self.__rooms[0].addAdjRoom(self.__rooms[4])
        self.__rooms[4].addAdjRoom(self.__rooms[0])
        self.makeAdjacentRooms()
    def makeAdjacentRooms(self):
        # makes random adjacencies between rooms
        for i in range(3, len(self.__rooms)):
            self.adjRoom(i)
        self.findPlayer(self.__parentNode)
        self.setUp(self.__tup, self.__map.get_size()[0])
    def adjRoom(self, currNodeIndex):
        # sets the adjacencies of the given room
        possibleEdges = self.__fullAdjList[currNodeIndex].copy()
        numOfEdges = random.randint(0, len(possibleEdges)-1)
        while len(self.__rooms[currNodeIndex].getAdjRooms())<=numOfEdges:
            if len(possibleEdges) == 0:
                return
            adjRoom = random.choice(possibleEdges)
            if self.__rooms[adjRoom] in self.__rooms[currNodeIndex].getAdjRooms():
                possibleEdges.remove(adjRoom)
            else:
                self.__rooms[currNodeIndex].addAdjRoom(self.__rooms[adjRoom])
                self.__rooms[adjRoom].addAdjRoom(self.__rooms[currNodeIndex])

    def getVisibleRoom(self, pos):
        #returns the image of the room clicked on by the player
        for i in range (len(self.__rooms)):
            if self.__rooms[i].getDisplay().collidepoint(pos):
                return self.__rooms[i]

        return None
    def setUp(self,tup, length):
        #sets up the display of the map on cameras
        #tup is the location of the top middle point of the map
        roomHeight = 70
        roomLength = 70
        pygame.draw.polygon(self.__map, "white", [(length / 2, 0), (length, roomHeight), (0, roomHeight)], 1)
        self.__rooms[9].setDisplay(pygame.draw.polygon(self.__map, "white", [(length/2, 0), (length, roomHeight), (0, roomHeight)], 3))
        # Since python does coordinate from top left to bottom right, it was easier to build the self.__map the same way
        # as a result, we need to start from room index 9 and go down
        roomIndex = 8
        for i in range (3):
            for j in range(3):
                if (i==2 and j==1):
                    display = pygame.draw.rect(self.__map, "white", pygame.Rect(((j) * roomLength, (i + 1) * roomHeight), (roomLength, roomHeight)), 2)
                    self.__rooms[0].setDisplay(display)

                else:
                    display = pygame.draw.rect(self.__map, "white", pygame.Rect(((j) * roomLength, (i + 1) * roomHeight), (roomLength, roomHeight)), 2)
                    self.__rooms[roomIndex].setDisplay(display)
                    roomIndex-=1
        self.displayDoors(self.__map)

        pygame.draw.circle(self.__map, "green", ((1.5) * roomLength, (3.5) * roomHeight), 3)
        self.fixRects(tup)

    def display(self, screen):
        screen.blit(self.__map, self.__tup)
    def fixRects(self, tup): #fixes the placement of the rooms to the desired location
        for room in self.__rooms:
            room.getDisplay().x += tup[0]
            room.getDisplay().y += tup[1]
    def displayDoors(self, screen):
        # displays the corridors on the map
        hallLength = 20
        hallWidth = 10
        startX =hallLength/2
        startY = hallWidth/2
        for currRoom in (self.__rooms[:-1]):
            # goes through the bottoms six rooms and displays doors based on room display placement
            for adjRoom in currRoom.getAdjRooms():
                if(currRoom.getDisplay().centerx < adjRoom.getDisplay().centerx) and (currRoom.getDisplay().centery == adjRoom.getDisplay().centery):
                    pygame.draw.rect(screen, "white", pygame.Rect((currRoom.getDisplay().midright[0]-startX, currRoom.getDisplay().midright[1]-startY),
                                                                  (hallLength, hallWidth)))

                elif (currRoom.getDisplay().centery > adjRoom.getDisplay().centery)and (currRoom.getDisplay().centerx == adjRoom.getDisplay().centerx):
                    pygame.draw.rect(screen, "white", pygame.Rect(
                        (currRoom.getDisplay().midtop[0] - startY, currRoom.getDisplay().midtop[1] - startX),
                        (hallWidth, hallLength)))
        for currRoom in self.__rooms[6:]: #checks if the top 3 rooms are connected to the triangle room
            for adjRoom in currRoom.getAdjRooms():
                if adjRoom == self.__rooms[9]:
                    pygame.draw.rect(screen, "white", pygame.Rect(
                        (currRoom.getDisplay().midtop[0] - startY, currRoom.getDisplay().midtop[1] - startX),
                        (hallWidth, hallLength)))



    def getDisplay(self):
        return self.__display
#this file contains the different pages displayed to the player
import random
import pygame
import InterfaceLib
import Objects
pygame.font.init()
pygame.mixer.init()
class Page:
    #abstract class that will never be used
    def display(self, screen):
        return
    def checkButtons(self, mousePos):#runs when mouse is clicked
        return
    def checkUpButtons(self, mousePos):# runs when mouse is released
        return
    def timedEvent(self):# runs after a specified amount of milliseconds
        return
class End(Page): #the end page which only displays for 2 seconds
    def __init__(self, jumpScareImg):
        self.__jumpImg = jumpScareImg
        pygame.time.set_timer(pygame.USEREVENT, 2000)
    def timedEvent(self):
        return HomeScreen()
    def display(self, screen):
        # the math is just of display the image in the center
        screen.blit(self.__jumpImg, (self.__jumpImg.get_rect(center = (screen.get_width()// 2, screen.get_height()// 2))))
class Game(Page):
    scaryFont = pygame.font.SysFont("chiller", 50)
    def __init__(self, difficulty, duration):
        pygame.mixer.music.load("./Assets/Room Audio.mp3")
        self.__difficulty = 15-difficulty
        #This will be used to determine how fast the dolls will move
        # (ex. self.__difficulty = 5 means the dolls have a chance to move every 5 seconds)
        self.__battery = 200
        self.__batterySurf = InterfaceLib.Slider((1000, 50), 99, "Power",(200, 100), 200)
        self.__batterySurf.setColor("green")
        self.__duration = duration
        self.__currTime = 0
        pygame.time.set_timer(pygame.USEREVENT+1, 60000)#runs every minute
        self.__rooms = []
        for i in range(5):
            self.__rooms.append(Objects.Room())
        self.__mouseOffset = 0
        artRoom = Objects.CamRoom("Art Room.png")
        self.__rooms.append(artRoom)
        bedRoom = Objects.CamRoom("Bed Room.png")
        self.__rooms.append(bedRoom)
        chairRoom = Objects.CamRoom("Chair Room.png")
        self.__rooms.append(chairRoom)
        plantRoom = Objects.CamRoom("Plant Room.png")
        self.__rooms.append(plantRoom)
        TVRoom = Objects.CamRoom("TV Room.png")
        self.__rooms.append(TVRoom)
        self.__map = Objects.Map(self.__rooms, self.__rooms[0])
        self.getGoodMap()
        self.__dolls = {"bald": Objects.Doll(TVRoom), "pretty": Objects.Doll(plantRoom),
                        "sliver": Objects.Doll(artRoom),"momo": Objects.AudioDoll(self.__rooms[9])}
        self.__dolls["bald"].addImage(Objects.Sprite(350, 500, "./Assets/Bald Sprite.png"))
        self.__dolls["bald"].addEnd("./Assets/Bald Jump 2.jpg")
        self.__dolls["pretty"].addImage(Objects.Sprite(850, 500, "./Assets/Pretty Sprite.png"))
        self.__dolls["pretty"].addEnd("./Assets/Pretty Jump 1.jpg")
        self.__dolls["sliver"].addImage(Objects.Sprite(600, 450, "./Assets/Sliver Sprite.png"))
        self.__dolls["sliver"].addEnd("./Assets/Sliver Jump.jpg")
        self.__dolls["momo"].addImage(Objects.Sprite(500, 400, "./Assets/Momo Sprite.png"))
        self.__dolls["momo"].addEnd("./Assets/Momo Jump 2.jpg")
        for doll in self.__dolls.values():
            doll.getStartRoom().addOccupant(doll)
        self.__camsOn = False
        self.__visCam = self.__rooms[random.randint(1, 9)]
        self.__gameOver = False
        self.__mainRoom = Objects.Sprite(1280/2 , 800/2, "Main Room.png")
        #self.__camBtn = pygame.draw.rect(self.__mainRoom.getImage(), (0, 0, 0, 0), pygame.Rect(300, 300, 200, 100))
        self.__camBtn = pygame.Surface((200, 150))
        self.__camBtn.set_alpha(0)# makes button transparent
        self.__camRect = self.__camBtn.get_rect(center = (350, 350))
        self.__mainRoom.getImage().blit(self.__camBtn, self.__camRect)
        self.__audioBtn = Game.scaryFont.render("Play Audio", True, "white", "red")
        self.__time = Game.scaryFont.render(str(self.__duration-self.__currTime)+" hour(s) left", True, "white")
        self.__timeRect = self.__time.get_rect(center = (150, 80))
        self.__audioRect = self.__audioBtn.get_rect(center = (1150, 300))
        pygame.time.set_timer(pygame.USEREVENT, self.__difficulty*1000)
        self.initFlashlight()
        # for the hallways in the main room [left, center, right]
    def getGoodMap(self):# makes sure the map is all interconnected before returning
        while True:
            self.__map.getRandomMap()
            self.__map.findPlayer(self.__rooms[0])
            if self.__map.checkRoomsConnected():
                return
            self.__map.clearAdjacentRooms()
    def timer(self):# used for keeping track of in-game time
        self.__currTime+=1
        self.__time = Game.scaryFont.render(str(self.__duration-self.__currTime)+" hour(s) left", True, "white")
        if self.__currTime>=self.__duration:
            pygame.time.set_timer(pygame.USEREVENT + 1, 0)
            return End(pygame.image.load("Main Room End.png"))
    def initFlashlight(self):
        # Shout out to MattROse on pygame reddit cuz figuring this out was a nightmare lol
        #Still don't fully understand how this works but we move on
        windowX = 1280
        windowY = 800
        self.__cover = pygame.image.load("Cover.png")
        # Basically I make a image that I put the transparent circle onto
        # This cover makes it so that the user can't through the halls except the circle
        self.__light = pygame.Surface((400, 400), pygame.SRCALPHA)# makes "light" circle transparent
        pygame.draw.circle(self.__light, (0, 0, 0, 200), (200, 200), 100)  #100 is the radius
        self.__coverRect = self.__cover.get_rect(topleft = (0, 0))
        self.__mainRoom.getImage().blit(self.__cover, self.__coverRect)
    def toggleCams(self):
        if self.__camsOn:
            self.__camsOn = False
        else:
            self.__camsOn = True
    def resetRoom(self):
        self.__mainRoom.reset()
        self.__cover = pygame.image.load("Cover.png")
        self.__map.mainRoom(self.__mainRoom.getImage())
        self.__mainRoom.getImage().blit(self.__cover, self.__coverRect)
    def flashRoom(self, mousePos):
        self.__mainRoom.reset()
        self.__cover = pygame.image.load("Cover.png")
        self.__map.mainRoom(self.__mainRoom.getImage())
        self.__cover.blit(self.__light, (mousePos[0]+175+self.__mouseOffset, mousePos[1]-175), special_flags=pygame.BLEND_RGBA_SUB)
        self.__mainRoom.getImage().blit(self.__cover, self.__coverRect)
        self.__map.flashRoom((mousePos[0]+self.__mouseOffset, mousePos[1]))
        self.__battery -=1
        self.__batterySurf.add(-1)
    def display(self, screen):
        # checks if cams are on (if the battery is out don't display this)
        if self.__camsOn and self.__battery > 0:
            self.__battery -= 5/(60*self.__difficulty)
            self.__batterySurf.add(-5 / (60*self.__difficulty))
            if self.__visCam == self.__rooms[0]:
                self.__visCam = self.__rooms[random.randint(1, 9)]
                self.toggleCams()
            else:
                self.__visCam.display(screen)
            screen.blit(self.__audioBtn, self.__audioRect)
            self.__map.display(screen)
        else:
            self.__mainRoom.display(screen)
            #self.__map.mainRoom(screen)
            #screen.blit(self.__cover, self.__coverRect )
            self.scrollRoom()
        self.__batterySurf.render(screen)
        screen.blit(self.__time, self.__timeRect)
    def scrollRoom(self): #checks if A or D is pressed and runs the method to scroll the main room
        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] and self.__mainRoom.getRect().x < 0:
            self.scroll(20)
            #-510
        if keys[pygame.K_d] and self.__mainRoom.getRect().x > -710:
            self.scroll(-20)
            #0
    def scroll(self, i):
        self.__mainRoom.move(i, 0)
        self.__camRect.x += i
        self.__mouseOffset -= i
    def timedEvent(self):
        end = self.__map.moveDolls()# move the dolls after the time
        if end != None:
            pygame.time.set_timer(pygame.USEREVENT+1, 0)
            pygame.mixer.music.load("./Assets/Death Sound.mp3")
            pygame.mixer.music.play()
            return End(end)
    def checkUpButtons(self, mousePos):
        self.resetRoom() #so the flash light goes away

    def checkButtons(self, mousePos):
        if self.__camsOn:
            clickRoom = self.__map.getVisibleRoom(mousePos) # displays the clicked room
            if clickRoom != None:
                self.__visCam = clickRoom
            if self.__audioRect.collidepoint(mousePos): # checks if the audio btn is clicked
                pygame.mixer.music.play()
                self.__map.playAudio(self.__visCam)
                #self.__visCam.playAudio()
        else:
            if self.__camRect.collidepoint(mousePos):
                self.toggleCams()
            if self.__battery > 0:
                self.flashRoom(mousePos)



class HomeScreen(Page):
    title = pygame.font.SysFont("chiller", 150)
    btns = pygame.font.SysFont("chiller", 100)
    def __init__(self):
        self.__background = pygame.image.load("./Assets/Pretty Jump 2.jpg")
        self.__gameBtn = Objects.Sprite(250, 350, HomeScreen.btns.render("Start", False, "dark red"))
        self.__tutorialBtn = Objects.Sprite(250, 500, HomeScreen.btns.render("Help", False, "dark red"))
        self.__settingBtn = Objects.Sprite(250, 650, HomeScreen.btns.render("Contract Details", False, "dark red"))
        #self.__duration = dur #units in minutes
        #self.__difficulty = diff
        self.__mapPreset = False
        self.__title = HomeScreen.title.render("Dolly's Dollhouse", True, " dark red")
    def display(self, screen):
        screen.blit(self.__background, (380, 20))
        screen.blit(self.__gameBtn.getImage(), self.__gameBtn.getRect())
        screen.blit(self.__tutorialBtn.getImage(), self.__tutorialBtn.getRect())
        screen.blit(self.__settingBtn.getImage(), self.__settingBtn.getRect())
        screen.blit(self.__title, (30, 30))
    def gameBtnIsClicked(self, pos):
        if self.__gameBtn.collidePoint(pos):
            return True
        return False
    def tutorialBtnIsClicked(self, pos):
        if self.__tutorialBtn.collidePoint(pos):
            return True
        return False
    def settingBtnIsClicked(self, pos):
        if self.__settingBtn.collidePoint(pos):
            return True
        return False
    def checkButtons(self, mousePos):
        if self.gameBtnIsClicked(mousePos):
            level = open("Levels", "r") #file reading for the difficulty and duration
            content = level.readlines()
            level.close()
            return Game(int(content[0]), int(content[1]))
        if self.tutorialBtnIsClicked(mousePos):
            return Tutorial()
        if self.settingBtnIsClicked(mousePos):
            return Settings()

class Tutorial(Page):
    def __init__(self):
        self.__pages = [pygame.image.load("./Assets/Tutorial.jpg"),pygame.image.load("./Assets/Tutorial (1).jpg"), pygame.image.load("./Assets/Tutorial (2).jpg")]
        self.__currPage = 0
        self.__rect = self.__pages[0].get_rect(center = (1280/2, 800/2))
    def checkButtons(self, mousePos):
        self.__currPage+=1
        if self.__currPage >=3:
            # move to the next page if clicked
            return HomeScreen()
    def display(self, screen):
        screen.blit(self.__pages[self.__currPage], self.__rect)

class Settings(Page):
    scaryTitle = pygame.font.SysFont("chiller", 150)
    scaryFont = pygame.font.SysFont("chiller", 50)
    scaryFontSmall = pygame.font.SysFont("chiller", 40)
    def __init__(self):
        self.__title = Settings.scaryTitle.render("Job Details", True, "white")
        self.__diff = Settings.scaryFont.render("Previous Experience (0 is beginner, 10 is expert)", True, "white")
        self.__dur = Settings.scaryFont.render("Work Shift Length", True, "white")
        level = open("Levels", "r")
        content = level.readlines()
        diff = int(content[0])
        dur = int(content[1])
        level.close()
        self.__diffSlide = InterfaceLib.Slider((50, 350), 9, "Experience", (500, 100), round(500*diff/10))
        self.__durSlide = InterfaceLib.Slider((50, 600), 9, "Duration in hours", (500, 100), round(500*dur/10))
        #self.__agreement1 = Settings.scaryFontSmall.render("By pressing the confirm button below, I agree to the terms below", True, "white")
        self.__agreement1 = Settings.scaryFontSmall.render(
             "I understand that Dolly's dollhouse will",
            True, "white")

        self.__agreement2 = Settings.scaryFontSmall.render(
            "NOT be held liable under ANY circumstances",
            True, "white")

        self.__confirm = Settings.scaryFont.render("Confirm", True, "white", "green")
        self.__confirmRect = self.__confirm.get_rect(center = (900, 550))
        #Objects.Sprite(750, 700, (100, 50))
    def display(self, screen):
        settings = pygame.Surface((1280, 800))#screen size
        #settings.fill("black")
        settings.blit(self.__title, (50, 0))
        settings.blit(self.__diff, (50, 250))
        self.__diffSlide.render(settings)
        settings.blit(self.__dur, (50, 500))
        settings.blit(self.__agreement1, (650, 400))
        settings.blit(self.__agreement2, (650, 450))
        self.__durSlide.render(settings)
        settings.blit(self.__confirm, self.__confirmRect)
        screen.blit(settings, (0, 0))
        self.__diffSlide.changeValue()
        self.__durSlide.changeValue()
    def confirmClicked(self):

        if pygame.mouse.get_pressed()[0]:
            mousePos = pygame.mouse.get_pos()
            if self.__confirmRect.collidepoint(mousePos):
                return True
        return False

    def checkButtons(self, mousePos):
        mousePos = pygame.mouse.get_pos()
        if self.__confirmRect.collidepoint(mousePos):
            level = open("Levels", "w") #editing the txt file with the newly set difficulty and duration
            duration = self.__durSlide.getRoundValue()
            if duration ==0:
                duration = 1
            level.write(str(self.__diffSlide.getRoundValue())+"\n")
            level.write(str(duration)+"\n")
            level.close()
            return HomeScreen()

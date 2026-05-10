"""This file is not my own code, I simply tweaked code taken from online sources to decrease
the amount of time I spent on aesthetics in my project. 

Credits:

Slider class: user12291970 on StackOverflow from https://stackoverflow.com/questions/65482148/creating-sliders-using-pygame
"""
import pygame

#d = pygame.display.set_mode((500, 500))
pygame.init()
# Takes rectangle's size, position and a point. Returns true if that
# point is inside the rectangle and false if it isnt.

class Button:
    def __init__(self, x, y, image, color, text):
        self.__x = x
        self.__y = y
        if isinstance(image, tuple):
            # tuple should be the width and length of the pygame Surface
            # Originally this was supposed to be another constructor, but apparently python doesn't do that
            self.__image = pygame.Surface(image)
            self.__image.fill("white")
        else:
            self.__image = pygame.image.load(image)
        self.__rect = self.__image.get_rect(center = (x, y))
        self.__visible = False
        self.__image.fill(color)

def pointInRectanlge(px, py, rw, rh, rx, ry):
    if px > rx and px < rx + rw:
        if py > ry and py < ry + rh:
            return True
    return False


# Blueprint to make sliders in the game
class Slider:
    def __init__(self, position: tuple, upperValue: int = 9,
                 text: str = "Pos",
                 outlineSize: tuple = (300, 100), sliderWidth: int = 50) -> None:
        self.position = position
        self.outlineSize = outlineSize
        self.text = text
        self.sliderWidth = sliderWidth
        self.upperValue = upperValue
        self.color = "red"

    # returns the current value of the slider
    def setColor(self, color):
        self.color = color
    def getValue(self) -> float:
        return self.sliderWidth / (self.outlineSize[0] / self.upperValue)

    # renders slider and the text showing the value of the slider
    def add(self, value):
        self.sliderWidth += value
    def render(self, display) -> None:
        # draw outline and slider rectangles
        pygame.draw.rect(display, "black", (self.position[0], self.position[1],
                                            self.outlineSize[0], self.outlineSize[1]))
        pygame.draw.rect(display, self.color, (self.position[0], self.position[1], self.sliderWidth, self.outlineSize[1]))

        pygame.draw.rect(display, "white", (self.position[0], self.position[1],
                                              self.outlineSize[0], self.outlineSize[1]), 4)
        pygame.draw.rect(display, self.color, (self.position[0]+self.sliderWidth-5, self.position[1],
                                          10, self.outlineSize[1]))

        if self.text != "":

            # determite size of font
            self.font = pygame.font.Font(pygame.font.get_default_font(), int((15 / 100) * self.outlineSize[1]))

            # create text surface with value
            valueSurf = self.font.render(f"{self.text}: {round(self.getValue())}", True, "white")

            # centre text
            textx = self.position[0] + (self.outlineSize[0] / 2) - (valueSurf.get_rect().width / 2)
            texty = self.position[1] + (self.outlineSize[1] / 2) - (valueSurf.get_rect().height / 2)

            display.blit(valueSurf, (textx, texty))



    # allows users to change value of the slider by dragging it.
    def changeValue(self) -> None:
        # If mouse is pressed and mouse is inside the slider
        mousePos = pygame.mouse.get_pos()
        if pointInRectanlge(mousePos[0], mousePos[1]
                , self.outlineSize[0], self.outlineSize[1], self.position[0], self.position[1]):
            if pygame.mouse.get_pressed()[0]:
                # the size of the slider
                self.sliderWidth = mousePos[0] - self.position[0]

                # limit the size of the slider
                if self.sliderWidth < 1:
                    self.sliderWidth = 0
                if self.sliderWidth > self.outlineSize[0]:
                    self.sliderWidth = self.outlineSize[0]
    def getRoundValue(self):
        return round(self.getValue())



"""slider = Slider((0, 100), 9, "Difficulty", (300, 100), 50)
s = pygame.Surface((300, 300))

clock = pygame.time.Clock()
while True:
    pygame.event.get()
    d.fill(("black"))

    slider.render(s)
    d.blit(s, (0, 0))

    pygame.display.flip()
    clock.tick(60)"""
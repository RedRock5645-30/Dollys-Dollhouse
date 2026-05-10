import pygame
import Game
from sys import exit

pygame.init()
screen = pygame.display.set_mode((1280 , 800))
clock = pygame.time.Clock()
pygame.time.set_timer(pygame.USEREVENT, 1000)
page = Game.HomeScreen()
rooms = []
while True:# so that the game keeps replaying user exits
        for event in pygame.event.get():
            if (event.type == pygame.QUIT):
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mousePos = pygame.mouse.get_pos()
                newPage = page.checkButtons(mousePos)
                if newPage != None: #only returns something if the page changes
                    page = newPage
            if event.type == pygame.MOUSEBUTTONUP:
                mousePos = pygame.mouse.get_pos()
                page.checkUpButtons(mousePos)
            if event.type == pygame.USEREVENT:
                    end = page.timedEvent()
                    if end != None:#only returns something if the page changes
                        page = end
            if event.type == pygame.USEREVENT+1:
                try:
                    end = page.timer()# since this is a method that only exists in Game, the try catch is needed
                    if end != None:
                        page = end
                except:
                    continue
        screen.fill((0, 0, 0)) #resets the screen
        page.display(screen)
        pygame.display.flip()
        clock.tick(60)
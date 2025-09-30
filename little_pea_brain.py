import numpy as np
import cv2
import math
import statistics as stat
import random as rand
import pygame

pygame.init()
pygame.mixer.init()

sWidth = 1000
sHeight = 500

FPS = 120

screen = pygame.display.set_mode((sWidth, sHeight))
pygame.display.set_caption("Little Pea Brain V0.1")

#Image assets
cursor = pygame.image.load("LPB_V0.1/assets/pencil.png")
background = pygame.image.load("LPB_V0.1/assets/background.png")
hardBackground = pygame.image.load("LPB_V0.1/assets/hardBackground.png")
hellBackground = pygame.image.load("LPB_V0.1/assets/hellBackground.png")
pauseButton = pygame.image.load("LPB_V0.1/assets/pauseButton.png")
heart = pygame.image.load("LPB_V0.1/assets/heart.png")
missingHeart = pygame.image.load("LPB_V0.1/assets/missingHeart.png")
brain = pygame.image.load("LPB_V0.1/assets/brain.png")
deadScreen = pygame.image.load("LPB_V0.1/assets/deadScreen.png")

home = pygame.image.load("LPB_V0.1/assets/home.png")
homeDim = pygame.image.load("LPB_V0.1/assets/homeDim.png")
playButton = pygame.image.load("LPB_V0.1/assets/playButton.png")
easyModeButton = pygame.image.load("LPB_V0.1/assets/easyMode.png")
hardModeButton = pygame.image.load("LPB_V0.1/assets/hardMode.png")
hellModeButton = pygame.image.load("LPB_V0.1/assets/hellMode.png")
quitButton = pygame.image.load("LPB_V0.1/assets/quitButton.png")

instructionsButton = pygame.image.load("LPB_V0.1/assets/howtoplay.png")
instructions1 = pygame.image.load("LPB_V0.1/assets/instructions1.png")
instructions2 = pygame.image.load("LPB_V0.1/assets/instructions2.png")
instructions3 = pygame.image.load("LPB_V0.1/assets/instructions3.png")
instructions4 = pygame.image.load("LPB_V0.1/assets/instructions4.png")
instructions5 = pygame.image.load("LPB_V0.1/assets/instructions5.png")
instructions6 = pygame.image.load("LPB_V0.1/assets/instructions6.png")
instructions7 = pygame.image.load("LPB_V0.1/assets/instructions7.png")
instructions8 = pygame.image.load("LPB_V0.1/assets/instructions8.png")
instructions9 = pygame.image.load("LPB_V0.1/assets/instructions9.png")
lArrow = pygame.image.load("LPB_V0.1/assets/lArrow.png")
rArrow = pygame.image.load("LPB_V0.1/assets/rArrow.png")
xButton = pygame.image.load("LPB_V0.1/assets/xButton.png")

pauseMenu = pygame.image.load("LPB_V0.1/assets/pauseMenu.png")
resumeButton = pygame.image.load("LPB_V0.1/assets/resumeButton.png")
menuButton = pygame.image.load("LPB_V0.1/assets/menuButton.png")

triangle = pygame.image.load("LPB_V0.1/assets/triangle.png")
square = pygame.image.load("LPB_V0.1/assets/square.png")
pentagon = pygame.image.load("LPB_V0.1/assets/pentagon.png")
hexagon = pygame.image.load("LPB_V0.1/assets/hexagon.png")
star = pygame.image.load("LPB_V0.1/assets/star.png")

body = pygame.image.load("LPB_V0.1/assets/body.png")
happyHead = pygame.image.load("LPB_V0.1/assets/happyHead.png")
sadHead = pygame.image.load("LPB_V0.1/assets/sadHead.png")
cryingHead = pygame.image.load("LPB_V0.1/assets/cryingHead.png")
stressedHead = pygame.image.load("LPB_V0.1/assets/stressedHead.png")
nosebleedHead = pygame.image.load("LPB_V0.1/assets/nosebleedHead.png")

#Audio assets
backgroundMusic = pygame.mixer.Sound("LPB_V0.1/assets/backgroundMusic.wav")
click1 = pygame.mixer.Sound("LPB_V0.1/assets/click1.wav")
click2 = pygame.mixer.Sound("LPB_V0.1/assets/click2.wav")
laugh1 = pygame.mixer.Sound("LPB_V0.1/assets/laugh1.wav")
laugh2 = pygame.mixer.Sound("LPB_V0.1/assets/laugh2.wav")
laugh3 = pygame.mixer.Sound("LPB_V0.1/assets/laugh3.wav")
cry1 = pygame.mixer.Sound("LPB_V0.1/assets/cry1.wav")
cry2 = pygame.mixer.Sound("LPB_V0.1/assets/cry2.wav")
cry3 = pygame.mixer.Sound("LPB_V0.1/assets/cry3.wav")
fart1 = pygame.mixer.Sound("LPB_V0.1/assets/fart1.wav")
fart2 = pygame.mixer.Sound("LPB_V0.1/assets/fart2.wav")
fart3 = pygame.mixer.Sound("LPB_V0.1/assets/fart3.wav")
pageflip = pygame.mixer.Sound("LPB_V0.1/assets/page.wav")
deathSound = pygame.mixer.Sound("LPB_V0.1/assets/deathSound.wav")

#Function for reading the shapes drawn by the user
#A bit more detailed of an explanation is given in the concept/skill tracking document
def readSides(points):
    #Creating a numpy array of the points drawn by the user in pygame
    array = np.array(points, np.int32)
    array = array.reshape((-1, 1, 2))
    
    #Creating an image from the array and converting to grayscale
    shapeArray = np.zeros((1000, 1000, 3), np.uint8)
    cv2.fillPoly(shapeArray, [array], (255, 255, 255))
    filled = cv2.cvtColor(shapeArray, cv2.COLOR_BGR2GRAY)

    #Thresholding
    #The "_" represents a value that is not important and is voided
    _, thresholdImage = cv2.threshold(filled, 100, 255, 0)

    #Defining contours
    #RETR_EXTERNAL signifies that we are only looking for external contour (general shape)
    #CHAIN_APPROX_SIMPLE signifies that the contour are being approximized (to conserve memory)
    contour, _ = cv2.findContours(thresholdImage, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    sideLengths = []

    #Calculating the lengths of the sides and appending them to a list
    #0.03 is a leniency value which controls how much a part of a contour can be bent to be its own `side
    sides = cv2.approxPolyDP(contour[0], 0.03 * cv2.arcLength(contour[0], True), True)
    for i in range(len(sides)):
        #Calculates side lengths using pythagorean theorem on every side
        a = tuple(sides[i][0])
        b = tuple(sides[(i+1) % len(sides)][0])
        length = math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)
        sideLengths.append(length)
    
    #Calculating the standard deviation of the lengths to find variability
    lengthDeviation = stat.stdev(sideLengths)

    #If side lengths are too drastically different, do not return the number of sides of the shape
    if lengthDeviation > 40:
        return "not regular"
    else:
        return len(sides)

#Variables for gameplay and other functions
play = True
mouseDown = False
points = []
reading = False

difficulty = 0

#Function for displaying the instructions
def instructions():
    global play

    reading = True    
    
    page = 0
    
    #Only displaying instructions while the user is playing and has not left instructions page yet
    while reading == True and play == True:

        screen.blit(homeDim, (0, 0))

        mousePos = pygame.mouse.get_pos()

        #Taking input through events
        for event in pygame.event.get():
            #If the user quits
            if event.type == pygame.QUIT:
                reading = False
                play = False
            #If the user clicks
            if event.type == pygame.MOUSEBUTTONDOWN:
                #Buttons that check if the user clicked on them
                #Previous page button (decreases page by 1 and jumps to end if at beginning)
                if mousePos[0] > 20 and mousePos[0] < 60 and mousePos[1] > 215 and mousePos[1] < 285:
                    page -= 1
                    if page < 0:
                        page = 8
                    pageflip.play()
                #Next page button (increases page by 1 and jumps to beginning if at end)
                elif mousePos[0] > 940 and mousePos[0] < 980 and mousePos[1] > 215 and mousePos[1] < 285:
                    page += 1
                    if page > 8:
                        page = 0
                    pageflip.play()
                #Leave instructions button
                elif mousePos[0] > 900 and mousePos[0] < 930 and mousePos[1] > 50 and mousePos[1] < 80:
                    click1.play()
                    reading = False

        #Displaying the buttons and shifting them down 5 pixels if the user is hovering
        if mousePos[0] > 20 and mousePos[0] < 60 and mousePos[1] > 215 and mousePos[1] < 285:
            screen.blit(lArrow, (20, 220))
        else:
            screen.blit(lArrow, (20, 215))
        
        if mousePos[0] > 940 and mousePos[0] < 980 and mousePos[1] > 215 and mousePos[1] < 285:
            screen.blit(rArrow, (940, 220))
        else:
            screen.blit(rArrow, (940, 215))
        
        if mousePos[0] > 900 and mousePos [0] < 930 and mousePos[1] > 50 and mousePos[1] < 80:
            screen.blit(xButton, (900, 55))
        else:
            screen.blit(xButton, (900, 50))

        #Displaying the page that correlates to the page that the user is on
        if page == 0:
            screen.blit(instructions1, (100, 50))
        elif page == 1:
            screen.blit(instructions2, (100, 50))
        elif page == 2:
            screen.blit(instructions3, (100, 50))
        elif page == 3:
            screen.blit(instructions4, (100, 50))
        elif page == 4:
            screen.blit(instructions5, (100, 50))
        elif page == 5:
            screen.blit(instructions6, (100, 50))
        elif page == 6:
            screen.blit(instructions7, (100, 50))
        elif page == 7:
            screen.blit(instructions8, (100, 50))
        elif page == 8:
            screen.blit(instructions9, (100, 50))

        pygame.display.flip()
        pygame.time.Clock().tick(FPS)

#Function for displaying the home screen
def homeScreen():
    global play, difficulty
    
    pygame.mouse.set_visible(True)

    while play == True:

        screen.blit(home, (0, 0))

        mousePos = pygame.mouse.get_pos()

        #Taking input        
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                play = False
            #Looking for clicks
            elif event.type == pygame.MOUSEBUTTONDOWN:
                #If the play button is clicked
                if mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 150 and mousePos[1] < 200:
                    click2.play()
                    mainGame()
                #If the difficulty button is clicked, cycles through difficulty levels
                elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 225 and mousePos[1] < 275:
                    if difficulty == 0:
                        difficulty = 1
                    elif difficulty == 1:
                        difficulty = 2
                    else:
                        difficulty = 0
                    click2.play()
                #If the instructions button is clicked
                elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 300 and mousePos[1] < 350:
                    click2.play()
                    instructions()
                #If the quit button is clicked
                elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 400 and mousePos[1] < 450:
                    play = False

        #The rest of the function is just displaying the buttons and shifting them 5 pixels lower if the user is hovering them
        if mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 150 and mousePos[1] < 200:
            screen.blit(playButton, (200, 155))
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)

            if difficulty == 0:
                screen.blit(easyModeButton, (200, 225))
            elif difficulty == 1:
                screen.blit(hardModeButton, (200, 225))
            else:
                screen.blit(hellModeButton, (200, 225))

            screen.blit(instructionsButton, (200, 300))

            screen.blit(quitButton, (200, 400))
        
        elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 225 and mousePos[1] < 275:
            
            if difficulty == 0:
                screen.blit(easyModeButton, (200, 230))
            elif difficulty == 1:
                screen.blit(hardModeButton, (200, 230))
            else:
                screen.blit(hellModeButton, (200, 230))
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)

            screen.blit(playButton, (200, 150))

            screen.blit(instructionsButton, (200, 300))

            screen.blit(quitButton, (200, 400))
    
        elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 300 and mousePos[1] < 350:
            screen.blit(instructionsButton, (200, 305))
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)

            screen.blit(playButton, (200, 150))

            if difficulty == 0:
                screen.blit(easyModeButton, (200, 225))
            elif difficulty == 1:
                screen.blit(hardModeButton, (200, 225))
            else:
                screen.blit(hellModeButton, (200, 225))

            screen.blit(quitButton, (200, 400))

        elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 400 and mousePos[1] < 450:
            screen.blit(quitButton, (200, 405))
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)

            screen.blit(playButton, (200, 150))

            if difficulty == 0:
                screen.blit(easyModeButton, (200, 225))
            elif difficulty == 1:
                screen.blit(hardModeButton, (200, 225))
            else:
                screen.blit(hellModeButton, (200, 225))

            screen.blit(instructionsButton, (200, 300))

        else:
            screen.blit(playButton, (200, 150))

            if difficulty == 0:
                screen.blit(easyModeButton, (200, 225))
            elif difficulty == 1:
                screen.blit(hardModeButton, (200, 225))
            else:
                screen.blit(hellModeButton, (200, 225))

            screen.blit(instructionsButton, (200, 300))

            screen.blit(quitButton, (200, 400))

            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

        pygame.display.flip()
        pygame.time.Clock().tick(FPS)

#Function for displaying the pause screen
#Effectively the same thing as the homeScreen function but with different buttons and conditions
def pauseScreen():

    global play

    paused = True    
                
    while paused == True and play == True:

        screen.blit(pauseMenu, (0, 0))

        mousePos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                paused = False
                play = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                if mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 150 and mousePos[1] < 200:
                    paused = False
                    click2.play()
                elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 250 and mousePos[1] < 300:
                    click1.play()
                    homeScreen()
                elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 350 and mousePos[1] < 400:
                    play = False
            
        if mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 150 and mousePos[1] < 200:
            screen.blit(resumeButton, (200, 155))
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)

            screen.blit(menuButton, (200, 250))

            screen.blit(quitButton, (200, 350))

        elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 250 and mousePos[1] < 300:
            screen.blit(menuButton, (200, 255))
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)

            screen.blit(resumeButton, (200, 150))

            screen.blit(quitButton, (200, 350))

        elif mousePos[0] > 200 and mousePos[0] < 800 and mousePos[1] > 350 and mousePos[1] < 400:
            screen.blit(quitButton, (200, 355))
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND)

            screen.blit(menuButton, (200, 250))

            screen.blit(resumeButton, (200, 150))

        else:
            pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

            screen.blit(resumeButton, (200, 150))

            screen.blit(menuButton, (200, 250))

            screen.blit(quitButton, (200, 350))

        pygame.display.flip()
        pygame.time.Clock().tick(FPS)

#Starting a clock to watch time passed
clock = pygame.time.Clock()

font = pygame.font.SysFont("Eras Bold ITC", 30)

#Dictionary to store high scores
highScores = {
    "easy": 0,
    "hard": 0,
    "hell": 0
}

#Function for the main game loop
def mainGame():
    global clock, play, mouseDown, points, difficulty, dead, highScores

    pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_ARROW)

    #Setting default values
    score = 0
    health = 5
    dead = True
    enemyX = 1000


    #Changing multipliers based on difficulty
    if difficulty == 0:
        speedMultiplier = 0.5
        scoreMultiplier = 1
    elif difficulty == 1:
        speedMultiplier = 1.5
        scoreMultiplier = 1.25
    else:
        speedMultiplier = 3
        scoreMultiplier = 1.5

    #Main gameplay
    while play == True:
        #Changing background depending on difficulty
        if difficulty == 0:
            screen.blit(background, (0, 0))
        elif difficulty == 1:
            screen.blit(hardBackground, (0, 0))
        else:
            screen.blit(hellBackground, (0, 0))

        #Displaying the baby and changing its head depending on how much health it has left
        screen.blit(body, (650, 180))
        if health == 5:
            screen.blit(happyHead, (650, 180))
        elif health == 4:
            screen.blit(sadHead, (650, 180))
        elif health == 3:
            screen.blit(cryingHead, (650, 180))
        elif health == 2:
            screen.blit(stressedHead, (650, 180))
        else:
            screen.blit(nosebleedHead, (650, 180))

        #Score image
        screen.blit(brain, (505, 125))

        mousePos = pygame.mouse.get_pos()

        #Converting the cursor to a pencil if the cursor is in the drawing zone
        if mousePos[0] <= 500 and mousePos[1] >= 120:
            screen.blit(cursor, (mousePos[0], mousePos[1] - 17))
            pygame.mouse.set_visible(False)
        else:
            pygame.mouse.set_visible(True)

        #Displaying the pause button and shifting it down if hovering
        if mousePos[0] > 960 and mousePos [0] < 990 and mousePos[1] > 130 and mousePos[1] < 160:
            screen.blit(pauseButton, (960, 135))
        else:
            screen.blit(pauseButton, (960, 130))

        #Taking event input
        for event in pygame.event.get():
            #Close game if player closes window
            if event.type == pygame.QUIT:
                play = False
            
            #Ensures that if the user initially draws on left but moves to right, stops drawing
            elif mousePos[0] > 500 or mousePos[1] < 120:
                mouseDown = False
                points = []

            #Pause the game if the user clicks the pause button
            if mousePos[0] > 960 and mousePos [0] < 990 and mousePos[1] > 130 and mousePos[1] < 160:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    click1.play()
                    pauseScreen()

            #Drawing if the user is clicking in the drawing region
            elif mousePos[0] <= 500 and mousePos[1] >= 120:
                #Starts tracking points if the user's mouse is clicked
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouseDown = True
                    points = [event.pos]

                #Once the user lets go, use the readSides function to read the sides of the points tracked
                #Checks if the user properly killed the enemy
                elif event.type == pygame.MOUSEBUTTONUP:
                    mouseDown = False
                    #try statement ensures that any faulty user input doesnt screw everything up
                    #also deals with problems relating to moving the mouse too far right/up and clicking instead of drawing
                    try:
                        #Calling the readSides function to determine the number of sides in the drawing
                        shape = readSides(points)

                        #Triangle
                        if enemyNum == 1 and shape == 3:
                            #Kills the enemy and resets its position
                            defeated = True
                            enemyX = 1000
                            dead = True
                            #Adding score proportional to difficulty
                            score += 100 * scoreMultiplier
                        #Square
                        elif enemyNum == 2 and shape == 4:
                            defeated = True
                            enemyX = 1000
                            dead = True
                            score += 100 * scoreMultiplier
                        #Pentagon
                        elif enemyNum == 3 and shape == 5:
                            defeated = True
                            enemyX = 1000
                            dead = True
                            score += 200 * scoreMultiplier
                        #Hexagon
                        elif enemyNum == 4 and shape == 6:
                            defeated = True
                            enemyX = 1000
                            dead = True
                            score += 200 * scoreMultiplier
                        #Star
                        elif enemyNum == 5 and shape == 10:
                            defeated = True
                            enemyX = 1000
                            dead = True
                            score += 100 * scoreMultiplier
                        #If the user failed to draw the correct shape, play a sound effect
                        else:
                            fartNum = rand.randint(1,3)
                            if fartNum == 1:
                                fart1.play()
                            elif fartNum == 2:
                                fart2.play()
                            else:
                                fart3.play()
                        
                        #If the user drew the right shape, play a sound effect
                        if defeated == True:
                            defeated = False
                            laughNum = rand.randint(1, 3)
                            if laughNum == 1:
                                laugh1.play()
                            elif laughNum == 2:
                                laugh2.play()
                            else:
                                laugh3.play()

                    #If, for what ever reason, the ai cannot form a shape from the given points, reset the points and do not take input
                    #User knows their input was invalid because of sound effect
                    except:
                        points = []

                #Adding points as the mouse moves
                elif event.type == pygame.MOUSEMOTION:
                    if mouseDown == True:
                        points.append(event.pos)
        
        #If the user kills an enemy, generate a new one
        if dead == True:
            enemyNum = rand.randint(1, 5)
            dead = False

        #Drawing the enemy and setting a base speed depending on the random number chosen
        if enemyNum == 1:
            screen.blit(triangle, (enemyX, 10))
            baseSpeed = 5
        elif enemyNum == 2:
            screen.blit(square, (enemyX, 10))
            baseSpeed = 4
        elif enemyNum == 3:
            screen.blit(pentagon, (enemyX, 10))
            baseSpeed = 3
        elif enemyNum == 4:
            screen.blit(hexagon, (enemyX, 10))
            baseSpeed = 2
        else:
            screen.blit(star, (enemyX, 10))
            baseSpeed = 3

        #Moving the enemy at a speed proportional to difficulty
        enemyX -= baseSpeed * speedMultiplier

        #Checking if the enemy has reached the left side of the screen
        if enemyX <= -100:
            #Decreasing health by one and resetting the enemy
            health -= 1
            enemyX = 1000
            dead = True

            #Play a sound effect
            cryNum = rand.randint(1, 3)
            if cryNum == 1:
                cry1.play()
            elif cryNum == 2:
                cry2.play()
            else:
                cry3.play()

            #Stops drawing and resets the list of points
            mouseDown = False
            points = []

        #Checking if the player has lost
        if health == 0:
            #Stopping the background music and playing a sound effect
            backgroundMusic.stop()
            deathSound.play()

            #Updating high scores based on difficulty level #NOT WORKING
            if difficulty == 0:
                if highScores["easy"] < score:
                    highScores["easy"] = score
            elif difficulty == 1:
                if highScores["hard"] < score:
                    highScores["hard"] = score
            else:
                if highScores["hell"] < score:
                    highScores["hell"] = score

            #Get the time of death from clock
            timeOfDeathIMeanSleep = pygame.time.get_ticks()
            #timeUp is a variable used to track if the user is still watching death screen
            timeUp = False
            while timeUp == False:
                #Stops the program if the user quits
                #Only one event possible on this screen
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        timeUp = True
                        play = False

                #Wait 5 seconds on the death screen
                if pygame.time.get_ticks() >= timeOfDeathIMeanSleep + 5000:
                    timeUp = True

                #Displaying the death screen and final score
                screen.blit(deadScreen, (0, 0))
                finalScore = font.render("Final Score: " + str(int(score)), True, (255, 255, 255))
                screen.blit(finalScore, (0, 0))

                #Displaying the high score and if it was broken
                #If the previous high score was broken
                newBest = font.render("NEW BEST!", True, (255, 255, 255))
                
                #Displaying the correct high score depending on current difficulty
                if difficulty == 0:
                    best = font.render("High Score on Easy Mode: " + str(int(highScores["easy"])), True, (255, 255, 255))
                    if score == highScores["easy"]:
                        screen.blit(newBest, (800, 0))
                elif difficulty == 1:
                    best = font.render("High Score on Hard Mode: " + str(int(highScores["hard"])), True, (255, 255, 255))
                    if score == highScores["hard"]:
                        screen.blit(newBest, (800, 0))
                else:
                    best = font.render("High Score on Hell Mode: " + str(int(highScores["hell"])), True, (255, 255, 255))
                    if score == highScores["hell"]:
                        screen.blit(newBest, (800, 0))

                screen.blit(best, (300, 0))

                pygame.display.flip()
                clock.tick(FPS)

            #Restart the game from the home screen
            backgroundMusic.play(-1)
            homeScreen()
        
        #The True in rendering the text is to enable anti-aliasing
        scoreText = font.render(str(int(score)), True, (0, 0, 0))

        #Displaying the player's score
        screen.blit(scoreText, (560, 140))

        #Displaying the player's health
        #Red hearts
        for i in range(health):
            screen.blit(heart, (910 - i * 50, 130))

        #Missing hearts
        for i in range(5 - health):
            screen.blit(missingHeart, (710 + i * 50, 130))

        #Drawing points on the screen based on the points where the mouse is pressed
        if len(points) > 1:
            pygame.draw.lines(screen, (0, 0, 0), False, points, 3)

        pygame.display.flip()
        clock.tick(FPS)

#Starting the game for the first time
backgroundMusic.play(-1)
homeScreen()

pygame.quit()
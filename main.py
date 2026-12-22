import pygame
from lawyer import Lawyer
from companies import COMPANIES

pygame.init()

screen = pygame.display.set_mode((1280,720))
clock = pygame.time.Clock()
dialogueFont = pygame.font.Font(None, 28)
buttonFont = pygame.font.Font(None, 38)

bg_image = pygame.image.load('assets/courtroom.png').convert()
lawyer_sheet = pygame.image.load('assets/lawyersheet.png').convert_alpha()
rejectapprovedsheet = pygame.image.load('assets/rejectapprovedsheet.png').convert_alpha()
intermission = False

economy = 50
climate = 50

APPROVE = pygame.event.custom_type()
REJECT = pygame.event.custom_type()

def isPosInsideRect(pos : vec2d, rect) -> bool:
    if (rect.x < pos.x) and (pos.x < rect.x + rect.w):
        if (rect.y < pos.y) and (pos.y < rect.y + rect.h):
            return True
    return False

def getFrame(sheet, frame, width, height, scale):
    image = pygame.Surface((width, height), pygame.SRCALPHA)
    image.blit(sheet, (0, 0), ((frame * width), 0, width, height))
    image = pygame.transform.scale(image, (int(width * scale), int(height * scale)))
    return image



lawyer_default = getFrame(lawyer_sheet, 0, 512, 512, 0.5)
lawyer_sweating = getFrame(lawyer_sheet, 1, 512, 512, 0.5)
lawyer_angry = getFrame(lawyer_sheet, 2, 512, 512, 0.5)
lawyer_happy = getFrame(lawyer_sheet, 3, 512, 512, 0.5)

accepted = getFrame(rejectapprovedsheet, 0, 704, 704, 0.5)
rejected = getFrame(rejectapprovedsheet, 1, 704, 704, 0.5)

class vec2d:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Prompt:
    def __init__(self, pos: vec2d, size: vec2d):
        self.rect = pygame.Rect(pos.x, pos.y, size.x, size.y)
        self.text = ""

    def handleEvent(self, event):
        if event.type == pygame.TEXTINPUT:        
            self.text += event.text
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                submitted = self.text.strip()
                self.text = ""
                return submitted
        return None

    def draw(self, surface):
        pygame.draw.rect(surface, (255, 255, 255), self.rect)
        pygame.draw.rect(surface, (0, 0, 0), self.rect, 2)  

        textsurface = dialogueFont.render(self.text + "|", True, (0, 0, 0))
        inner = self.rect.inflate(-20, -20)
        offset = max(0, textsurface.get_width() - inner.w)
        surface.blit(textsurface, inner.topleft, (offset, 0, inner.w, inner.h))

class Dialogue:
    def __init__(self, pos : vec2d, size : vec2d):
        self.rect = pygame.Rect(pos.x, pos.y, size.x, size.y)  
        self.bgcolor = pygame.Color(254,248,236,180)
        self.bgsurface = pygame.Surface((size.x,size.y), pygame.SRCALPHA) #SRCAlpha surface needed to have alpha value
        pygame.draw.rect(self.bgsurface, self.bgcolor, self.bgsurface.get_rect())

        self.textcolor = pygame.Color(0,0,0,100)
        self.text = "text"

    #wrap function: wraps the text made by big boy claude
    def wrap(self, maxWidth):
        lines = []
        line = ""
        for word in self.text.split(" "):
            test = word if not line else line + " " + word
            if dialogueFont.size(test)[0] <= maxWidth:
                line = test
                continue

            if line:
                lines.append(line)
            line = ""
            # a single word wider than the box gets split by character
            for ch in word:
                if line and dialogueFont.size(line + ch)[0] > maxWidth:
                    lines.append(line)
                    line = ""
                line += ch

        lines.append(line)
        return lines

    def draw(self, surface):
        surface.blit(self.bgsurface, self.rect.topleft)

        inner = self.rect.inflate(-20, -20)
        y = inner.top
        for line in self.wrap(inner.w):
            if y + dialogueFont.get_height() > inner.bottom:
                break   # out of vertical space
            textsurface = dialogueFont.render(line, True, self.textcolor)
            surface.blit(textsurface, (inner.left, y))
            y += dialogueFont.get_height() + 4

    def say(self, text: str):
        if intermission:
            return
        #the ai tends to respond with special characters need to remove them
        text = text.replace("*", "").replace("’", "'").replace("—", " - ")
        text = text.replace("“", '"').replace("”", '"').replace("…", "...")
        self.text = " ".join(text.split())

#stamp class thanks to claude
class Stamp:
    def __init__(self, duration=3.0, fade=0.5):
        self.duration = duration
        self.fade = fade
        self.image = None
        self.time = 0

    def play(self, image):
        self.image = image.copy()
        self.time = 0

    def draw(self, surface, center, dt):
        if self.image is None:
            return
        self.time += dt
        if self.time >= self.duration:
            self.image = None
            return
        
        strength = min(1, self.time / self.fade, (self.duration - self.time) / self.fade)
        self.image.set_alpha(int(255 * strength))
        surface.blit(self.image, self.image.get_rect(center=center))

stamp = Stamp()

class Button:
    def __init__(self, pos : vec2d, size : vec2d, text: str):
        self.rect = pygame.Rect(pos.x, pos.y, size.x, size.y)  
        self.defaultColor = pygame.Color(255,255,255)
        self.color = self.defaultColor

        self.id = text
        self.textcolor = pygame.Color(0,0,0)
        self.textsurface = buttonFont.render(text, True, self.textcolor)

    def draw(self, surface):
        mx,my = pygame.mouse.get_pos()
        mousePos = vec2d(mx,my)
        self.color = self.defaultColor
        if isPosInsideRect(mousePos, self.rect):
            self.color = pygame.Color(150,150,150)

        pygame.draw.rect(surface, self.color, self.rect)

        x,y = self.rect.topleft
        surface.blit(self.textsurface, (x + 10, y + 10))

    def clickEvent(self, clickPos):
        x,y = clickPos
        if isPosInsideRect(vec2d(x,y), self.rect):
            if self.id == 'Approve':
                stamp.play(accepted)
                pygame.event.post(pygame.event.Event(APPROVE))
            elif self.id == 'Reject':
                stamp.play(rejected)
                pygame.event.post(pygame.event.Event(REJECT))

lastCompany = 0
testLawyer = Lawyer()
testLawyer.newCase(COMPANIES[lastCompany])

approveButton = Button(vec2d(100,600), vec2d(150,70), "Approve")
denyButton = Button(vec2d(1080, 600), vec2d(150,75), "Reject")
testDialogue = Dialogue(vec2d(360, 360), vec2d(600,200))
promptBox = Prompt(vec2d(360, 600), vec2d(600, 70))
pygame.key.set_repeat(400, 35)   # holding backspace keeps deleting

testDialogue.say(testLawyer.opening)

a = 0;
while True:
    dt = clock.tick(60) / 1000.0;

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            break;
        if event.type == pygame.MOUSEBUTTONDOWN:
            if intermission:
                continue
            if event.button == 1: # left click  
                approveButton.clickEvent(event.pos)
                denyButton.clickEvent(event.pos)

        if event.type == APPROVE:
            economy += testLawyer.economy
            climate += testLawyer.clean
            testDialogue.say(f'Thank you your honor! Economy changed by: {testLawyer.economy} Climate changed by: {testLawyer.clean} next company coming in 5 seconds')
            intermission = True
        if event.type == REJECT:
            testDialogue.say(f'Nooo i hate you your honor! next company coming in 5 seconds')
            intermission = True

        
        message = promptBox.handleEvent(event)
        if message:
            testDialogue.say('thinking...')            
            response = testLawyer.request(message)
            testDialogue.say(response)            
                
    if intermission:
        a += dt
        if a >= 5:
            a =0
            intermission = False
            lastCompany += 1
            testLawyer.newCase(COMPANIES[lastCompany])
            testDialogue.say(testLawyer.opening)

    screen.blit(bg_image)
    denyButton.draw(screen)
    approveButton.draw(screen)
    testDialogue.draw(screen)
    promptBox.draw(screen)

    imgrect = lawyer_happy.get_rect()
    imgrect.centerx = screen.get_rect().centerx + 30
    imgrect.bottom  = 350
    screen.blit(lawyer_happy, imgrect)

    #basic hud
    econText = buttonFont.render(f"Economy: {economy}/100", True, (255, 255, 255))
    climateText = buttonFont.render(f"Climate: {climate}/100", True, (255, 255, 255))
    hintText = buttonFont.render(f'Hint: {testLawyer.weakness}', True, (255,255,255))
    screen.blit(econText, (20, 20))
    screen.blit(climateText, (20, 55))
    screen.blit(hintText, (20, 90))

    stamp.draw(screen, imgrect.center, dt)

    pygame.display.flip()

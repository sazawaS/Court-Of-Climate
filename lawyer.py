import dotenv
from google import genai

dotenv.load_dotenv()

class Lawyer:
    def __init__(self):
        self.client = genai.Client()
        self.answer = None
        self.busy = False
        self.economy = 0
        self.clean = 0

    def newCase(self, company):
        name, project, econ, clean, weakness = company
        self.economy = econ
        self.clean = clean
        self.lastId = None   # to forget the previous case
        self.persona = (
            f"You are the slick lawyer for {name}, which wants to build {project}. "
            f"The player is the judge. Secret weakness: {weakness}. Dodge it at first, "
            "admit it nervously if asked directly. Under 40 words, plain text."
        )
        self.opening = f"Your Honor, {name} requests approval for {project}!"


    def request(self, message):
        try:
            extra = {"previous_interaction_id": self.lastId} if self.lastId else {} #used to remember the previous messages unless its a new case
            result = self.client.interactions.create(
                model="gemini-3.5-flash-lite",
                system_instruction=self.persona,
                input=message, **extra)
            self.lastId = result.id
            self.answer = result.output_text
            return result.output_text
        except Exception as e:
            print(e)
            self.answer = "Sorry your honor, there was an Error, you may check the terminal."
        self.busy = False
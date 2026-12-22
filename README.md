# Court-Of-Climate
**Team Name: Hollow Void**

Welcome to Court Of Climate! In this fun and interactive game you play as a judge who decides if corporations get to start their shady businesses in your city! 

You need to manage the economy points and the climate points of your city a AI data center might cause the river to go dry but it will cause a lot of job oppurtunities in the area, so you must balance economy and climate while playing!

**How is this related to AI with Climate Change**
The corporations are represented by a LLM (using genai in python) with a custom system prompt. You need to question the lawyer to see if their project is good for your city or not and decide if you want to approve or deny! 

Its a simple video game whioch can be used to generate awareness!

**How to play the game?**
You need to have a gemini API key of your own, im not uploadiing my own here. Put it in the same directory in .env as GEMINI_API_KEY='your key here'

**How did I make the game?**
I used python and pygame for the graphics and used the genai library for the AI responses.
The graphics are generated using Gemini

**Problems and bugs**
Whenever the AI is thinking a response, the game gets frozen because im not using a different thread. 
There are other facial expressions for the lawyer but I didnt have time to implement them.

<img width="1906" height="1078" alt="introduction" src="https://github.com/user-attachments/assets/71568cd4-c753-4575-8282-f965540b5eab" />
<img width="1917" height="1078" alt="image" src="https://github.com/user-attachments/assets/cf6c2015-9b21-4ecf-b3b4-e2aae1f422d0" />


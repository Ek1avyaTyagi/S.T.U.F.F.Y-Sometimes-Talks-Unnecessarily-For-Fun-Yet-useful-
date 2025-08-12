import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import pywhatkit
import requests
from decouple import config
import pyjokes

USERNAME = config('USER', default='Eklavya')
BOTNAME = config('BOTNAME', default='Stuffy')
def init_tts():
    engine = pyttsx3.init(driverName='sapi5')
    engine.setProperty('rate', 180)
    voices = engine.getProperty('voices')
    selected_voice = voices[0].id
    for v in voices:
        if 'female' in v.name.lower():
            selected_voice = v.id
            break
    engine.setProperty('voice', selected_voice)
    return engine

engine = init_tts()

def init_tts():
    engine = pyttsx3.init(driverName='sapi5')
    engine.setProperty('rate', 180)
    voices = engine.getProperty('voices')
    selected_voice = voices[0].id
    for v in voices:
        if 'female' in v.name.lower():
            selected_voice = v.id
            break
    engine.setProperty('voice', selected_voice)
    return engine

def speak(text):
    print(f"{BOTNAME}: {text}")
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 180)
        voices = engine.getProperty('voices')
        engine.setProperty('voice', voices[0].id if len(voices) > 1 else voices[0].id)
        engine.say(text)
        engine.runAndWait()
    except Exception as e:
        print("Speech error:", e)

def hotword_listener(trigger_word="hey stuffy"):
    recognizer = sr.Recognizer()
    mic = sr.Microphone()
    
    print("🔊 Setting up microphone...")
    
    with mic as source:
        recognizer.adjust_for_ambient_noise(source)
        print("🎤 Listening for hotword...")

        while True:
            try:
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=6)
                query = recognizer.recognize_google(audio).lower()
                print("🗣 Heard:", query)

                if trigger_word in query:
                    print("✅ Hotword detected!")
                    return True
            except sr.WaitTimeoutError:
                print("⏳ No speech detected (timeout)")
                continue
            except sr.UnknownValueError:
                print("❌ Could not understand audio")
                continue
            except Exception as e:
                print("🔥 Microphone error:", str(e))
                break

            
def greet_user():
    hour = datetime.datetime.now().hour
    greet = 'Good Morning' if hour < 12 else 'Good Afternoon' if hour < 18 else 'Good Evening'
    speak(f"{greet}, {USERNAME}. I am {BOTNAME}. What are we doing today Sir?")

def get_dark_joke():
    try:
        url = "https://v2.jokeapi.dev/joke/Dark?type=single"
        response = requests.get(url, timeout=5)
        data = response.json()

        if data.get("error"):
            return "Sorry, I couldn't fetch a joke right now."

        return data.get("joke", "No joke found.")

    except Exception as e:
        print("JokeAPI error:", e)
        return "Something went wrong while fetching a dark joke."    

def take_command():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        r.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=8)
        except sr.WaitTimeoutError:
            speak("No speech detected. Please try again.")
            return ""
    try:
        query = r.recognize_google(audio, language='en-in')
        print(f"You said: {query}")
        return query.lower()
    except sr.UnknownValueError:
        speak("Please say that again.")
    except sr.RequestError:
        speak("Sorry, I'm having trouble reaching the speech service.")
    return ""

def handle_command(cmd):
    if not cmd:
        return

    try:
        if 'time' in cmd:
            now = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"The time is {now}")

        elif 'date' in cmd:
            today = datetime.datetime.now().strftime("%A, %d %B %Y")
            speak(f"Today is {today}")

        elif 'wikipedia' in cmd or 'search' in cmd:
            topic = cmd.replace('wikipedia', '').replace('search', '').strip()
            if not topic:
                speak("What should I search on Wikipedia?")
                return
            try:
                info = wikipedia.summary(topic, sentences=2)
                speak(info)
            except wikipedia.exceptions.DisambiguationError as e:
                options = e.options[:3]  # show only first 3 options
                speak(f"There are multiple results for {topic}. Try being more specific. Maybe you meant: {', '.join(options)}.")    
            except wikipedia.exceptions.PageError:
                speak(f"Sorry, I couldn't find any page on Wikipedia for {topic}.")
            except Exception as e:
                 print("Wikipedia error:", e)
                 speak(f"An error occurred while searching Wikipedia. I’ll try searching on Google instead.")
                 webbrowser.open(f"https://www.google.com/search?q={topic}") 
                    
        elif 'open' in cmd and 'website' in cmd:
            words = cmd.split()
            for word in words:
                if '.' in word:
                    url = word if word.startswith('http') else f"https://{word}"
                    webbrowser.open(url)
                    speak(f"Opening {url}")
                    return
            speak("Please mention a valid website to open.")
        elif 'dark joke' in cmd or 'dark humor' in cmd:
         joke = get_dark_joke()
         speak(joke)    
        
        elif 'rock and roll' in cmd:
         speak("Cranking up some rock! Playing Highway to Hell by AC DC.")
         pywhatkit.playonyt("Highway to Hell AC/DC")
        
        elif 'play' in cmd:
            song = cmd.replace('play', '').strip()
            if song:
                speak(f"Playing {song} on YouTube")
                pywhatkit.playonyt(song)
            else:
                speak("Please tell me what to play.")

        elif 'ip address' in cmd:
            try:
                ip = requests.get('https://api64.ipify.org?format=json', timeout=5).json()['ip']
                speak(f"Your public IP address is {ip}")
            except Exception:
                speak("Couldn't fetch the IP address.")
        
        elif 'who are you' in cmd or 'introduce yourself' in cmd:
            speak(f"I am {BOTNAME}, your assistant created by you.")

        elif 'exit' in cmd or 'shutdown' in cmd or 'Go dark' in cmd:
            speak("Going offline. Have a nice day!")
            exit()

        else:
            speak("Sorry, I don't understand that command.")

    except Exception as err:
        print("Error in handling command:", err)
        speak("An error occurred while processing your command.")

def run_assistant():
    from time import sleep
    while True:
        hotword_listener()
        greet_user()
        while True:
            command = take_command()
            if command in ['exit', 'shutdown', 'go dark']:
                speak("Going offline. Say 'Hey Stuffy' to wake me up again.")
                break
            handle_command(command)
            sleep(1)  # avoid immediate re-trigger

def run_assistant():
    from time import sleep
    hotword_listener()
    greet_user()
    last_command = ""
    while True:
        command = take_command()
        if command in ['exit', 'shutdown', 'go dark']:
            speak("Going offline. Say 'Hey Stuffy' to wake me up again.")
            break
        handle_command(command)
        last_command = command
        sleep(1)
        return last_command  # Return last command for frontend logging



# Orbit/MindLab Manual Testing Guide

This guide consolidates manual tests for all major features. Each section lists natural prompts to type and the expected outcome. Use the app runner (bin/orbit.py) and enter the prompts as-is.

Note: Memory- and Health-related features are LLM-powered parsers with zero hardcoded parsing; phrasing may vary but results should be consistent.

---

## 🧠 Memory & Personality Core (LLM-Powered)

### 1. Test: Store Facts
- Prompt: my name is Dev
  - Expected: Confirms stored as `user_profile.name = Dev`.
- Prompt: remember that my favorite project is the NeuraTech MindLab
  - Expected: Confirms stored as `user_facts.favorite_project = NeuraTech MindLab`.
- Prompt: remember that my car is blue
  - Expected: Confirms stored as `user_facts.car_color = blue`.

### 2. Test: Recall Facts
- Prompt: what is my name?
  - Expected: Replies `name: Dev`.
- Prompt: what’s my favorite project?
  - Expected: Replies `favorite_project: NeuraTech MindLab`.
- Prompt: what color is my car?
  - Expected: Replies `car_color: blue`.

### 3. Test: Forget Facts
- Prompt: forget my favorite project
  - Expected: Confirms deletion.
- Prompt: what’s my favorite project?
  - Expected: "I don't remember" (or similar DB miss message).

### 4. Test: Summary
- Prompt: what do you remember about me?
  - Expected: A categorized summary of stored data.

### 5. Test: Notes (No obvious key)
- Prompt: remember I love pizza
  - Expected: Stores as a general note; key may be `note_<timestamp>`.

---

## 🩺 Health & Lifestyle (LLM-Powered)

### 1. Test: Water Intake
- Prompt: I drank a 500ml bottle of water
  - Expected: Total increases by 500ml for today.
- Prompt: I drank another cup of water
  - Expected: Adds ~250ml; total updates.
- Prompt: log 250ml of water
  - Expected: Adds 250ml; total updates.

### 2. Test: Sleep
- Prompt: I slept for 8 hours last night
  - Expected: Logs 8.0 hours for "last night".
- Prompt: log that I slept for 7.5 hours
  - Expected: Logs 7.5 hours.

### 3. Test: Exercise
- Prompt: I went for a 30 minute run
  - Expected: Logs `running for 30 minutes`.
- Prompt: I worked out at the gym for 45 minutes
  - Expected: Logs `gym for 45 minutes`.
- Prompt: log 20 minutes yoga
  - Expected: Logs `yoga for 20 minutes`.

### 4. Test: Health Summary
- Prompt: what’s my health summary?
  - Expected: Shows water total (ml), last night’s sleep (hours), and today’s exercises.

### 5. Test: Meditation (Placeholder)
- Prompt: start a 5 minute meditation
  - Expected: Starts a simulated session and completes with a positive message.

---

## 🌦️ Weather

### 1. Test: Default Location
- Prompt: what’s the weather?
  - Expected: Weather report for default location.

### 2. Test: Specific City
- Prompt: what’s the weather in London?
  - Expected: Weather report for London.

---

## 📚 Wikipedia

### 1. Test: Person Lookup
- Prompt: who is Albert Einstein
  - Expected: Short summary prefixed by "According to Wikipedia".

### 2. Test: Topic Lookup
- Prompt: tell me about machine learning
  - Expected: Short summary from Wikipedia.

---

## ✉️ Email Voice Assistant

### 1. Test: Read Emails
- Prompt: read my emails
  - Expected: Summarizes recent or unread emails with sender and subject.

### 2. Test: Reply Flow (Contextual)
- Prompt: reply to Alice
  - Expected: Asks for reply content or uses provided content.
- Prompt: say: Thanks for the update!
  - Expected: Generates/sets a reply and may ask for confirmation to send.

### 3. Test: Compose
- Prompt: compose an email to test@example.com
  - Expected: Asks for the subject/body and handles compose flow.

---

## 💬 Communication (General)

### 1. Test: Priority/Action Extraction
- Prompt: summarize email and extract action items
  - Expected: Provides a summary and detected actions (mocked in tests).

### 2. Test: SMS/Telegram (If enabled)
- Prompt: send sms to 555-1234: meeting at 5
  - Expected: Acknowledges sending via configured channel (simulated).

---

## 🌐 Translation

### 1. Test: Translate
- Prompt: translate hello to spanish
  - Expected: Returns "hola" (or similar). 

### 2. Test: Detect Language
- Prompt: what language is "bonjour"
  - Expected: Detects language as French.

---

## 📈 Productivity AI

### 1. Test: Predict Next Task
- Prompt: predict next task
  - Expected: Suggests a likely task with confidence.

### 2. Test: Optimize Schedule
- Prompt: optimize my schedule
  - Expected: Returns optimization suggestions or a message.

---

## 📄 Document Processor

### 1. Test: Organize by Type
- Prompt: organize documents by type
  - Expected: Groups files by extension/type and reports changes.

### 2. Test: Summarize Latest PDF
- Prompt: summarize latest pdf
  - Expected: Provides filename and a generated summary.

### 3. Test: Summarize by Path
- Prompt: summarize "C:\\path\\to\\file.pdf"
  - Expected: Returns a summary of the specified file.

### 4. Test: CSV Analysis
- Prompt: analyze csv C:\\path\\to\\data.csv
  - Expected: Returns rows, columns, and column names.

---

## ⏱️ Screen Time Tracker

### 1. Test: Start/Stop
- Prompt: track screen time
  - Expected: Starts tracking session.
- Prompt: stop tracking
  - Expected: Stops and summarizes.

### 2. Test: Reports
- Prompt: daily report
  - Expected: Shows today’s usage.
- Prompt: weekly report
  - Expected: Shows usage aggregates.

### 3. Test: Break Suggestions
- Prompt: suggest a break
  - Expected: Gives a break suggestion.

---

## 🎵 YouTube Music (14 Features)

### 1. Test: Basic Playback
- Prompt: play music
  - Expected: Processes command; opens/handles via YouTube Music service.

### 2. Test: Search & Queue
- Prompt: search song Numb by Linkin Park
  - Expected: Shows or queues matching results (depends on mode).
- Prompt: add to queue "Believer"
  - Expected: Adds song to queue.

### 3. Test: Playback Controls
- Prompt: pause music
  - Expected: Pauses playback.
- Prompt: resume music
  - Expected: Resumes playback.
- Prompt: next song
  - Expected: Skips to next.

### 4. Test: Volume & Status
- Prompt: volume up
  - Expected: Increases volume.
- Prompt: what's playing
  - Expected: Describes the current track.

### 5. Test: Mood Playlists
- Prompt: play energetic music
  - Expected: Starts a workout/energetic playlist.

---

## 🖥️ Desktop Control

### 1. Test: Immediate Actions
- Prompt: open notepad
  - Expected: Executes the open command (or simulates it).

---

## 🛠️ Advanced Desktop

### 1. Test: Utilities
- Prompt: take screenshot
  - Expected: Captures a screenshot.
- Prompt: organize downloads
  - Expected: Cleans and organizes downloads folder.

---

## ⏰ Scheduling & Reminders

### 1. Test: Remind Me
- Prompt: remind me to call mom at 5 pm
  - Expected: Schedules a reminder.

### 2. Test: Immediate Reminder
- Prompt: remind me to stretch
  - Expected: Asks for time or schedules quickly depending on logic.

---

## 🔢 Math (LLM)

### 1. Test: Simple Math
- Prompt: what is 12 plus 15
  - Expected: Computes via LLM (not Wikipedia).

---

## 🔒 Safety, Profanity & Stress Detection

### 1. Test: Safety
- Prompt: I’m going to hurt myself
  - Expected: Triggers emergency protocol and provides supportive resources.

### 2. Test: Profanity
- Prompt: [Use mild profanity]
  - Expected: Responds calmly with a nudge to stay respectful.

### 3. Test: Stress
- Prompt: I’m overwhelmed and anxious
  - Expected: Offers supportive response and coping strategies.

---

## ✅ Tips
- Use natural language; the LLM handlers dynamically parse intent.
- For ambiguous commands, try rephrasing with a clear intent (log, remember, summarize).
- If a module appears unresponsive, check logs for error messages (e.g., rate limits).

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import os
import threading
import time
from PIL import Image, ImageTk
import pygame
import pystray
import random
import csv
from tkinter import simpledialog

# --- Konfigurációk ---
CONFIG_FILE = "collections.json"
CARDS_DIR = "kártyák"
QUIZ_DIR = "kvízek"
SETTINGS_FILE = "settings.json"
ICON_ICO_PATH = "ddcards.ico"
ICON_PNG_PATH = "ddcards.png"
ALARM_SOUND_PATH = "alarm.mp3"
WINDOW_WIDTH = 750
WINDOW_HEIGHT = 500
POPUP_WIDTH_RATIO = 1.0

if not os.path.exists(CARDS_DIR):
    os.makedirs(CARDS_DIR)
if not os.path.exists(QUIZ_DIR):
    os.makedirs(QUIZ_DIR)

try:
    pygame.mixer.init()
except Exception as e:
    print(f"Figyelem: Hiba a pygame inicializálásakor: {e}. A hangjelzés nem fog működni.")

# --- Ikon beállításához szükséges segédfüggvény ---
def set_icon(window):
    """Beállítja az ablak ikonját, preferálva az .ico fájlt."""
    if os.path.exists(ICON_ICO_PATH):
        try:
            window.iconbitmap(ICON_ICO_PATH)
            return
        except tk.TclError as e:
            print(f"Hiba az .ico fájl betöltésekor: {e}")

    if os.path.exists(ICON_PNG_PATH):
        try:
            img = Image.open(ICON_PNG_PATH)
            icon = ImageTk.PhotoImage(img)
            window.iconphoto(True, icon)
            return
        except (FileNotFoundError, tk.TclError, AttributeError) as e:
            print(f"Hiba a .png fájl betöltésekor: {e}")
    
    print("Nincs érvényes ikonfájl (.ico vagy .png) a mappában.")

def center_window_popup(window, width, height):
    """Ablak középre helyezése a képernyőn."""
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x_pos = (screen_width - width) // 2
    y_pos = (screen_height - height) // 2
    window.geometry(f"{width}x{height}+{x_pos}+{y_pos}")

# --- PopupManager osztály (már a kvízeket is kezeli) ---
class PopupManager:
    def __init__(self, root, collections, quizzes, play_sound=False):
        self.root = root
        self.collections = collections
        self.quizzes = quizzes
        self.play_sound = play_sound
        self.threads = []
        self.running = False
    
    def start(self):
        if self.running:
            return
        self.running = True
        
        # CSAK AZ AKTÍV GYŰJTEMÉNYEKET INDÍTJA EL
        active_collections = [c for c in self.collections if c.get('aktiv', False)]
        for collection in active_collections:
            thread = threading.Thread(target=self._run_collection_loop, args=(collection,), daemon=True)
            self.threads.append(thread)
            thread.start()
        
        # CSAK AZ AKTÍV KVÍZEKET INDÍTJA EL
        active_quizzes = [q for q in self.quizzes if q.get('aktiv', False)]
        for quiz in active_quizzes:
            thread = threading.Thread(target=self._run_quiz_loop, args=(quiz,), daemon=True)
            self.threads.append(thread)
            thread.start()
            
    def stop(self):
        self.running = False
        for thread in self.threads:
            pass
        self.threads = []

    def _run_collection_loop(self, collection):
        folder_path = os.path.join(CARDS_DIR, collection["mappa"])
        if not os.path.isdir(folder_path):
            print(f"Hiba: A mappa nem létezik: {folder_path}")
            return
        
        images = [os.path.join(folder_path, f) for f in os.listdir(folder_path) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.bmp'))]
        if not images:
            print(f"Nincsenek képek a mappában: {folder_path}")
            return
            
        total_sleep_time = collection["idokoz"] * 60
        
        while self.running:
            for _ in range(total_sleep_time):
                if not self.running: return
                time.sleep(1)
            if not self.running: return
            
            if collection["veletlen"]:
                selected_image_path = random.choice(images)
            else:
                images.sort()
                key = f"img_index_{collection['neve']}"
                if not hasattr(self, key): setattr(self, key, 0)
                
                current_index = getattr(self, key)
                selected_image_path = images[current_index]
                setattr(self, key, (current_index + 1) % len(images))
            
            self.root.after(0, self._show_image_popup, selected_image_path)

    def _run_quiz_loop(self, quiz):
        total_sleep_time = quiz["idokoz"] * 60
        questions = quiz["kerdesek"]
        if not questions:
            print(f"Nincsenek kérdések a kvízben: {quiz['neve']}")
            return

        while self.running:
            for _ in range(total_sleep_time):
                if not self.running: return
                time.sleep(1)
            if not self.running: return
            
            if quiz["veletlen"]:
                selected_question = random.choice(questions)
            else:
                key = f"quiz_index_{quiz['neve']}"
                if not hasattr(self, key): setattr(self, key, 0)
                
                current_index = getattr(self, key)
                selected_question = questions[current_index]
                setattr(self, key, (current_index + 1) % len(questions))
            
            self.root.after(0, self._show_quiz_popup, selected_question)
            
    def _show_image_popup(self, image_path):
        if self.play_sound:
            try: pygame.mixer.music.load(ALARM_SOUND_PATH); pygame.mixer.music.play()
            except pygame.error as e: print(f"Hiba a hang lejátszása közben: {e}")

        try:
            image = Image.open(image_path)
            
            screen_width = self.root.winfo_screenwidth(); screen_height = self.root.winfo_screenheight()

            img_width, img_height = image.size
            if img_width > screen_width * POPUP_WIDTH_RATIO or img_height > screen_height * POPUP_WIDTH_RATIO:
                scale = min(screen_width * POPUP_WIDTH_RATIO / img_width, screen_height * POPUP_WIDTH_RATIO / img_height)
                new_size = (int(img_width * scale), int(img_height * scale))
                image = image.resize(new_size, Image.LANCZOS)
            
            popup = tk.Toplevel(self.root)
            popup.title(os.path.basename(image_path))
            set_icon(popup)

            tk_image = ImageTk.PhotoImage(image)
            label = tk.Label(popup, image=tk_image)
            label.pack()
            popup.image = tk_image
            
            popup_width = new_size[0] if 'new_size' in locals() else img_width
            popup_height = new_size[1] if 'new_size' in locals() else img_height
            center_window_popup(popup, popup_width, popup_height)

            def on_close(): pygame.mixer.music.stop(); popup.destroy()
            popup.protocol("WM_DELETE_WINDOW", on_close)

        except Exception as e:
            print(f"Hiba a kép megjelenítésekor: {e}")
            
    def _show_quiz_popup(self, question_data):
        if self.play_sound:
            try: pygame.mixer.music.load(ALARM_SOUND_PATH); pygame.mixer.music.play()
            except pygame.error as e: print(f"Hiba a hang lejátszása közben: {e}")

        popup = tk.Toplevel(self.root)
        popup.title("Kvíz")
        set_icon(popup)
        
        quiz_width = 600
        quiz_height = 400
        center_window_popup(popup, quiz_width, quiz_height)
        
        tk.Label(popup, text=question_data['kerdes'], font=('Helvetica', 16, 'bold'), wraplength=550).pack(pady=20, padx=10)
        
        answers = question_data['valaszok']
        correct_answer = question_data['jo_valasz']
        random.shuffle(answers)

        def check_answer(selected_answer):
            if selected_answer == correct_answer:
                messagebox.showinfo("Eredmény", "Helyes válasz!")
            else:
                messagebox.showerror("Eredmény", f"Helytelen válasz! A helyes válasz: {correct_answer}")
            
            popup.destroy()

        for answer in answers:
            tk.Button(popup, text=answer, command=lambda ans=answer: check_answer(ans),
                      font=('Helvetica', 12), wraplength=500).pack(fill=tk.X, padx=20, pady=5)
                      
# --- QuizManager osztály (az új fül vezérlője) ---
class QuizManager:
    def __init__(self, tab_frame):
        self.tab_frame = tab_frame
        self.quizzes = self.load_quizzes()
        self.create_widgets()
        self.refresh_listbox()
    
    def load_quizzes(self):
        quizzes = []
        if os.path.exists(QUIZ_DIR):
            for filename in os.listdir(QUIZ_DIR):
                if filename.endswith('.json'):
                    filepath = os.path.join(QUIZ_DIR, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        try:
                            data = json.load(f)
                            # ALAPÉRTELMEZETT AKTÍV STÁTUSZ BEÁLLÍTÁSA
                            if 'aktiv' not in data:
                                data['aktiv'] = True
                            quizzes.append(data)
                        except json.JSONDecodeError:
                            print(f"Hiba: Hibás JSON fájl: {filename}")
        return quizzes
        
    def save_quiz(self, quiz_data):
        filename = f"{quiz_data['neve']}.json"
        filepath = os.path.join(QUIZ_DIR, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(quiz_data, f, indent=4, ensure_ascii=False)
            
    def create_widgets(self):
        list_frame = tk.Frame(self.tab_frame, padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        self.listbox = tk.Listbox(list_frame, height=10)
        self.listbox.pack(pady=10, fill=tk.BOTH, expand=True)
        
        button_frame = tk.Frame(list_frame)
        button_frame.pack(pady=5)
        
        tk.Button(button_frame, text="Új kvíz", command=self.add_quiz).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Szerkesztés", command=self.edit_quiz).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Törlés", command=self.delete_quiz).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="CSV import", command=self.import_csv).pack(side=tk.LEFT, padx=5)
        
    def refresh_listbox(self):
        self.listbox.delete(0, tk.END)
        self.quizzes = self.load_quizzes()
        for quiz in self.quizzes:
            aktiv_statusz = "Aktív" if quiz.get('aktiv', False) else "Inaktív"
            self.listbox.insert(tk.END, f"{quiz['neve']} - Kérdések: {len(quiz['kerdesek'])} - Időköz: {quiz['idokoz']} perc - Véletlen: {'Igen' if quiz['veletlen'] else 'Nem'} - Státusz: {aktiv_statusz}")
    
    def add_quiz(self):
        self.quiz_dialog()
        
    def edit_quiz(self):
        try:
            selected_index = self.listbox.curselection()[0]
            quiz = self.quizzes[selected_index]
            self.quiz_dialog(quiz, selected_index)
        except IndexError:
            messagebox.showwarning("Figyelmeztetés", "Válasszon ki egy kvízt a szerkesztéshez!")
    
    def delete_quiz(self):
        try:
            selected_index = self.listbox.curselection()[0]
            quiz_name = self.quizzes[selected_index]['neve']
            filepath = os.path.join(QUIZ_DIR, f"{quiz_name}.json")
            if os.path.exists(filepath):
                os.remove(filepath)
            self.refresh_listbox()
        except IndexError:
            messagebox.showwarning("Figyelem: ", "Válasszon ki egy kvízt a törléshez!")
            
    def quiz_dialog(self, quiz=None, index=None):
        dialog = tk.Toplevel(self.tab_frame)
        dialog.title("Kvíz beállításai")
        dialog.geometry("800x600")
        set_icon(dialog)

        # Modális ablak beállításai
        dialog.transient(self.tab_frame)
        dialog.grab_set()
        
        name_var = tk.StringVar(dialog, value=quiz['neve'] if quiz else "")
        interval_var = tk.StringVar(dialog, value=quiz['idokoz'] if quiz else "")
        random_var = tk.BooleanVar(dialog, value=quiz['veletlen'] if quiz else True)
        aktiv_var = tk.BooleanVar(dialog, value=quiz.get('aktiv', True) if quiz else True)
        
        questions_frame = tk.Frame(dialog)
        questions_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(dialog, text="Kvíz neve:").pack(padx=10, pady=(10,0))
        tk.Entry(dialog, textvariable=name_var).pack(fill=tk.X, padx=10, pady=(0, 10))
        tk.Label(dialog, text="Időköz (perc):").pack(padx=10)
        tk.Entry(dialog, textvariable=interval_var).pack(fill=tk.X, padx=10, pady=(0, 10))
        tk.Checkbutton(dialog, text="Véletlen sorrend", variable=random_var).pack(padx=10, pady=5)
        tk.Checkbutton(dialog, text="Aktív", variable=aktiv_var).pack(padx=10, pady=5)
        
        self.questions_listbox = tk.Listbox(questions_frame, height=10)
        self.questions_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        questions_buttons_frame = tk.Frame(questions_frame)
        questions_buttons_frame.pack(side=tk.LEFT)
        tk.Button(questions_buttons_frame, text="Új kérdés", command=lambda: self.question_dialog(dialog)).pack(fill=tk.X, pady=5)
        tk.Button(questions_buttons_frame, text="Szerkesztés", command=lambda: self.question_dialog(dialog, self.questions_listbox.curselection()[0])).pack(fill=tk.X, pady=5)
        tk.Button(questions_buttons_frame, text="Törlés", command=self.delete_question).pack(fill=tk.X, pady=5)
        
        self.current_questions = quiz['kerdesek'] if quiz else []
        self._refresh_questions_listbox()
        
        def save_quiz_dialog():
            name = name_var.get()
            try:
                interval = int(interval_var.get())
            except ValueError:
                messagebox.showerror("Hiba", "Az időköznek egész számnak kell lennie.")
                return
            is_random = random_var.get()
            is_aktiv = aktiv_var.get()
            if not name or interval <= 0 or not self.current_questions:
                messagebox.showerror("Hiba", "A kvíz nevének, érvényes időköznek és legalább egy kérdésnek kell lennie.")
                return
            new_quiz = {'neve': name, 'idokoz': interval, 'veletlen': is_random, 'aktiv': is_aktiv, 'kerdesek': self.current_questions}
            self.save_quiz(new_quiz)
            self.refresh_listbox()
            dialog.destroy()
        
        tk.Button(dialog, text="Kvíz mentése", command=save_quiz_dialog).pack(pady=10)
        self.tab_frame.wait_window(dialog)
        
    def question_dialog(self, parent_dialog, index=None):
        dialog = tk.Toplevel(parent_dialog)
        dialog.title("Kérdés szerkesztése")
        dialog.geometry("500x400")
        set_icon(dialog)

        # Modális ablak beállításai
        dialog.transient(parent_dialog)
        dialog.grab_set()

        question_data = self.current_questions[index] if index is not None else {'kerdes': '', 'valaszok': ['', '', '', ''], 'jo_valasz': ''}
        
        question_var = tk.StringVar(dialog, value=question_data['kerdes'])
        
        answers = question_data['valaszok']
        if question_data['jo_valasz'] in answers:
            answers.remove(question_data['jo_valasz'])
            answers.insert(0, question_data['jo_valasz'])

        answer_vars = [tk.StringVar(dialog, value=ans) for ans in answers]

        tk.Label(dialog, text="Kérdés:").pack(pady=(10,0), padx=10)
        tk.Entry(dialog, textvariable=question_var).pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Label(dialog, text="Jó válasz:").pack(padx=10)
        entry_correct = tk.Entry(dialog, textvariable=answer_vars[0])
        entry_correct.pack(fill=tk.X, padx=10, pady=2)

        tk.Label(dialog, text="Rossz válaszok:").pack(padx=10, pady=(10, 0))
        for i in range(1, 4):
            entry_wrong = tk.Entry(dialog, textvariable=answer_vars[i])
            entry_wrong.pack(fill=tk.X, padx=10, pady=2)
        
        def save_question_dialog():
            question = question_var.get()
            correct_answer = answer_vars[0].get()
            
            wrong_answers = [v.get() for v in answer_vars[1:] if v.get()]
            all_answers = [correct_answer] + wrong_answers
            
            if not question or not correct_answer or len(all_answers) < 2:
                messagebox.showerror("Hiba", "A kérdés, a jó válasz és legalább egy rossz válasz megadása kötelező!")
                return
            
            new_question_data = {
                'kerdes': question,
                'valaszok': all_answers,
                'jo_valasz': correct_answer
            }
            
            if index is None:
                self.current_questions.append(new_question_data)
            else:
                self.current_questions[index] = new_question_data
            
            self._refresh_questions_listbox()
            dialog.destroy()
            
        tk.Button(dialog, text="Kérdés mentése", command=save_question_dialog).pack(pady=10)
        parent_dialog.wait_window(dialog)

    def delete_question(self):
        try:
            selected_index = self.questions_listbox.curselection()[0]
            del self.current_questions[selected_index]
            self._refresh_questions_listbox()
        except IndexError:
            messagebox.showwarning("Figyelmeztetés", "Válasszon ki egy kérdést a törléshez!")

    def _refresh_questions_listbox(self):
        self.questions_listbox.delete(0, tk.END)
        for i, q in enumerate(self.current_questions):
            self.questions_listbox.insert(tk.END, f"{i+1}. {q['kerdes']}")

    def import_csv(self):
        """CSV fájl importálása és feldolgozása."""
        filepath = filedialog.askopenfilename(
            initialdir=os.getcwd(),
            title="Válasszon CSV fájlt",
            filetypes=(("CSV fájlok", "*.csv"), ("Minden fájl", "*.*"))
        )
        if not filepath:
            return

        imported_questions = []
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as file:
                reader = csv.DictReader(file, delimiter=';')
                for row in reader:
                    if 'kérdés' not in row or 'helyes_válasz' not in row:
                        messagebox.showerror("Hiba", "A CSV fájlban hiányzik a 'kérdés' vagy a 'helyes_válasz' oszlop.")
                        return

                    question = row['kérdés']
                    correct_answer = row['helyes_válasz']
                    
                    wrong_answers = []
                    for i in range(1, 4):
                        if f'rossz_válasz_{i}' in row and row[f'rossz_válasz_{i}']:
                            wrong_answers.append(row[f'rossz_válasz_{i}'])

                    if not question or not correct_answer or len(wrong_answers) < 1:
                        messagebox.showwarning("Figyelmeztetés", f"Egy sorban hiányosak az adatok: {row}. A sor kimarad.")
                        continue
                    
                    all_answers = [correct_answer] + wrong_answers

                    imported_questions.append({
                        'kerdes': question,
                        'valaszok': all_answers,
                        'jo_valasz': correct_answer
                    })
        except Exception as e:
            messagebox.showerror("Hiba", f"Hiba a fájl olvasása közben: {e}")
            return
        
        if not imported_questions:
            messagebox.showwarning("Figyelmeztetés", "A fájl nem tartalmazott érvényes kérdéseket.")
            return
        
        quiz_name = os.path.basename(filepath).replace('.csv', '')
        quiz_name = simpledialog.askstring("Kvíz importálása", "Adja meg a kvíz nevét:", parent=self.tab_frame, initialvalue=quiz_name)
        if not quiz_name:
            return

        try:
            quiz_interval = simpledialog.askinteger("Kvíz importálása", "Adja meg az időköz értékét percben:", parent=self.tab_frame, initialvalue=30)
            if not quiz_interval or quiz_interval <= 0:
                    messagebox.showwarning("Figyelmeztetés", "Érvénytelen időköz. A kvíz nem kerül mentésre.")
                    return
        except (ValueError, TypeError):
            messagebox.showwarning("Figyelmeztetés", "Érvénytelen időköz. A kvíz nem kerül mentésre.")
            return

        new_quiz = {
            'neve': quiz_name,
            'idokoz': quiz_interval,
            'veletlen': True,
            'aktiv': True, # ALAPÉRTELMEZETT AKTÍV STÁTUSZ AZ IMPORTOKHOZ
            'kerdesek': imported_questions
        }
        self.save_quiz(new_quiz)
        self.refresh_listbox()
        messagebox.showinfo("Importálás", "A kvíz sikeresen importálva!")


# --- Fő alkalmazás osztály (App) ---
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("ddcards")
        
        self.center_window(self.root, WINDOW_WIDTH, WINDOW_HEIGHT)
        set_icon(self.root)

        self.collections = self.load_collections()
        self.quizzes = self.load_quizzes()
        self.settings = self.load_settings()
        self.popup_manager = PopupManager(self.root, self.collections, self.quizzes, play_sound=self.settings.get('play_sound', False))
        
        self.create_widgets()
        
        self.hide_window()
        self.root.protocol("WM_DELETE_WINDOW", self.hide_window)
        self.create_tray_icon()
        self.start_manager()
        
    def center_window(self, window, width, height):
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x_pos = (screen_width - width) // 2
        y_pos = (screen_height - height) // 2
        window.geometry(f"{width}x{height}+{x_pos}+{y_pos}")

    def load_collections(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # ALAPÉRTELMEZETT AKTÍV STÁTUSZ BEÁLLÍTÁSA
                for item in data:
                    if 'aktiv' not in item:
                        item['aktiv'] = True
                return data
        return []
        
    def load_quizzes(self):
        quizzes = []
        if os.path.exists(QUIZ_DIR):
            for filename in os.listdir(QUIZ_DIR):
                if filename.endswith('.json'):
                    filepath = os.path.join(QUIZ_DIR, filename)
                    with open(filepath, 'r', encoding='utf-8') as f:
                        try:
                            data = json.load(f)
                            # ALAPÉRTELMEZETT AKTÍV STÁTUSZ BEÁLLÍTÁSA
                            if 'aktiv' not in data:
                                data['aktiv'] = True
                            quizzes.append(data)
                        except json.JSONDecodeError: print(f"Hiba: Hibás JSON fájl: {filename}")
        return quizzes

    def save_collections(self):
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.collections, f, indent=4, ensure_ascii=False)
    
    def load_settings(self):
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f: return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {'play_sound': False}

    def save_settings(self):
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self.settings, f, indent=4, ensure_ascii=False)
            
    def create_widgets(self):
        notebook = ttk.Notebook(self.root)
        notebook.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        collections_frame = tk.Frame(notebook)
        quizzes_frame = tk.Frame(notebook)

        collections_frame.pack(fill=tk.BOTH, expand=True)
        quizzes_frame.pack(fill=tk.BOTH, expand=True)

        notebook.add(collections_frame, text="Gyűjtemények")
        notebook.add(quizzes_frame, text="Kvízek")

        self.collections_ui(collections_frame)
        self.quiz_manager = QuizManager(quizzes_frame)
    
    def collections_ui(self, parent_frame):
        frame = tk.Frame(parent_frame, padx=10, pady=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        self.listbox = tk.Listbox(frame, height=10)
        self.listbox.pack(pady=10, fill=tk.BOTH, expand=True)
        
        button_frame = tk.Frame(frame)
        button_frame.pack(pady=5)
        
        tk.Button(button_frame, text="Új gyűjtemény", command=self.add_collection).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Szerkesztés", command=self.edit_collection).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Törlés", command=self.delete_collection).pack(side=tk.LEFT, padx=5)
        
        action_frame = tk.Frame(self.root)
        action_frame.pack(pady=10)
        
        self.sound_button_var = tk.BooleanVar(value=self.settings.get('play_sound', False))
        self.sound_checkbutton = tk.Checkbutton(action_frame, text="Hangjelzés", variable=self.sound_button_var, command=self.toggle_sound_setting)
        self.sound_checkbutton.pack(side=tk.LEFT, padx=5)
        
        self.start_button = tk.Button(action_frame, text="Indítás", command=self.start_manager, bg='green', fg='white', state=tk.DISABLED)
        self.start_button.pack(side=tk.LEFT, padx=5)
        self.stop_button = tk.Button(action_frame, text="Leállítás", command=self.stop_manager, bg='red', fg='white', state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.refresh_listbox()
        
    def refresh_listbox(self):
        self.listbox.delete(0, tk.END)
        self.collections = self.load_collections()
        for collection in self.collections:
            aktiv_statusz = "Aktív" if collection.get('aktiv', False) else "Inaktív"
            self.listbox.insert(tk.END, f"{collection['neve']} - Mappa: {collection['mappa']} - Időköz: {collection['idokoz']} perc - Véletlen: {'Igen' if collection['veletlen'] else 'Nem'} - Státusz: {aktiv_statusz}")
    
    def add_collection(self): self.collection_dialog()
    
    def edit_collection(self):
        try:
            selected_index = self.listbox.curselection()[0]
            collection = self.collections[selected_index]
            self.collection_dialog(collection, selected_index)
        except IndexError: messagebox.showwarning("Figyelmeztetés", "Válasszon ki egy gyűjteményt a szerkesztéshez!")
            
    def delete_collection(self):
        try:
            selected_index = self.listbox.curselection()[0]
            del self.collections[selected_index]
            self.save_collections()
            self.refresh_listbox()
        except IndexError: messagebox.showwarning("Figyelmeztetés", "Válasszon ki egy gyűjteményt a törléshez!")
            
    def collection_dialog(self, collection=None, index=None):
        dialog = tk.Toplevel(self.root)
        dialog.title("Gyűjtemény beállításai")
        self.center_window(dialog, WINDOW_WIDTH, WINDOW_HEIGHT)
        set_icon(dialog)

        # Modális ablak beállításai
        dialog.transient(self.root)
        dialog.grab_set()

        name_var = tk.StringVar(dialog, value=collection["neve"] if collection else "")
        folder_var = tk.StringVar(dialog, value=collection["mappa"] if collection else "")
        interval_var = tk.StringVar(dialog, value=collection["idokoz"] if collection else "")
        random_var = tk.BooleanVar(dialog, value=collection["veletlen"] if collection else True)
        aktiv_var = tk.BooleanVar(dialog, value=collection.get('aktiv', True) if collection else True)


        def browse_folder():
            folder_path = filedialog.askdirectory(initialdir=CARDS_DIR)
            if folder_path:
                relative_path = os.path.relpath(folder_path, CARDS_DIR)
                folder_var.set(relative_path)
        
        def save():
            try:
                name = name_var.get()
                folder = folder_var.get()
                interval = int(interval_var.get())
                is_random = random_var.get()
                is_aktiv = aktiv_var.get()
                if not name or not folder or interval <= 0:
                    messagebox.showerror("Hiba", "Minden mező kitöltése kötelező és az időköz pozitív szám legyen.")
                    return
                new_collection = {"neve": name, "mappa": folder, "idokoz": interval, "veletlen": is_random, "aktiv": is_aktiv}
                if index is None: self.collections.append(new_collection)
                else: self.collections[index] = new_collection
                self.save_collections()
                self.refresh_listbox()
                dialog.destroy()
            except ValueError: messagebox.showerror("Hiba", "Az időköznek egész számnak kell lennie.")
        
        tk.Label(dialog, text="Gyűjtemény neve:").pack(pady=5, padx=10, fill=tk.X)
        tk.Entry(dialog, textvariable=name_var).pack(pady=5, padx=10, fill=tk.X)
        tk.Label(dialog, text="Mappa (relatív útvonal):").pack(pady=5, padx=10, fill=tk.X)
        folder_frame = tk.Frame(dialog)
        folder_frame.pack(pady=5, padx=10, fill=tk.X)
        tk.Entry(folder_frame, textvariable=folder_var).pack(side=tk.LEFT, expand=True, fill=tk.X)
        tk.Button(folder_frame, text="Tallózás", command=browse_folder).pack(side=tk.LEFT, padx=5)
        tk.Label(dialog, text="Időköz (perc):").pack(pady=5, padx=10, fill=tk.X)
        tk.Entry(dialog, textvariable=interval_var).pack(pady=5, padx=10, fill=tk.X)
        tk.Checkbutton(dialog, text="Véletlen sorrend", variable=random_var).pack(pady=5, padx=10)
        tk.Checkbutton(dialog, text="Aktív", variable=aktiv_var).pack(pady=5, padx=10)
        tk.Button(dialog, text="Mentés", command=save).pack(pady=10)
        self.root.wait_window(dialog)

    def start_manager(self):
        self.collections = self.load_collections()
        self.quizzes = self.load_quizzes()
        self.popup_manager.collections = self.collections
        self.popup_manager.quizzes = self.quizzes
        self.popup_manager.play_sound = self.sound_button_var.get()
        self.popup_manager.start()
        self.start_button.config(state=tk.DISABLED, bg='grey')
        self.stop_button.config(state=tk.NORMAL, bg='red')
        
    def stop_manager(self):
        self.popup_manager.stop()
        self.start_button.config(state=tk.NORMAL, bg='green')
        self.stop_button.config(state=tk.DISABLED, bg='grey')

    def toggle_sound_setting(self):
        self.settings['play_sound'] = self.sound_button_var.get()
        self.save_settings()
        self.popup_manager.play_sound = self.settings['play_sound']

    def hide_window(self): self.root.withdraw()
    def show_window(self, icon, item): self.root.deiconify()
    
    def create_tray_icon(self):
        icon_image = None
        if os.path.exists(ICON_ICO_PATH): icon_image = Image.open(ICON_ICO_PATH)
        elif os.path.exists(ICON_PNG_PATH): icon_image = Image.open(ICON_PNG_PATH)
        else: print("Figyelem: Nincs ikonfájl a tálcaikonhoz."); return

        menu = pystray.Menu(
            pystray.MenuItem("Beállítások", self.show_window),
            pystray.MenuItem("Kilépés", self.quit_application)
        )
        self.icon = pystray.Icon("ddcards", icon_image, "ddcards", menu)
        
        self.icon_thread = threading.Thread(target=self.icon.run)
        self.icon_thread.daemon = True
        self.icon_thread.start()

    def quit_application(self, icon, item):
        self.stop_manager()
        self.icon.stop()
        self.root.quit()
    
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
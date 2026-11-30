import customtkinter as ctk
from tkinter import *
import tkinter.filedialog
import menu_bar
import keyboard
from messagebox import MessageBox
import threading
import os

# Ignore CTkButton warning when using a PhotoImage
import warnings
warnings.filterwarnings("ignore", message="CTkButton Warning: Given image is not CTkImage*")

class UI(ctk.CTk):
    """The main UI Window"""

    FILE_DIALOG_EXTENSIONS = [("Rune++ files", "*.rune"), ("All files", "*.*")]

    def __init__(self):
        # Window setup
        super().__init__()
        self.set_title()
        self.attributes("-zoomed", True) # Full-screen
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        text_size = 15
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("green")
        icon_dir_path = os.path.dirname(__file__)
        self.run_icon_path = os.path.join(icon_dir_path, "run_icon.png")
        self.stop_icon_path = os.path.join(icon_dir_path, "stop_icon.png")
        self.run_icon_grey_path = os.path.join(icon_dir_path, "run_icon_grey.png")
        self.stop_icon_grey_path = os.path.join(icon_dir_path, "stop_icon_grey.png")
        # enabled_btn_colour is initialised after button is created; stored for when 
        # buttons are re-enabled
        self.enabled_btn_colour = None
        self.disabled_btn_colour = "grey"

        # Button callbacks
        self.open_file_callback = None
        self.save_as_callback = None
        self.save_callback = None
        self.run_callback = None
        self.stop_callback = None

        # Menu bar
        self.menu = menu_bar.MenuBar(
            bg="grey",
            activebackground="#36454F"
        )
        self.menu.register_open_file_callback(self.open_file_command)
        self.menu.register_save_as_callback(self.save_as_command)
        self.menu.register_save_callback(self.save_command)
        self.menu.register_run_callback(self.run_command)
        self.config(menu=self.menu)

        # Input() function thread handling, to replace the builtin function
        self.input_event = threading.Event()
        self.input_value = None

        # Text box
        self.text_box = ctk.CTkTextbox(self, font=(None, text_size))
        self.text_box.grid(row=0, column=0, columnspan=2, sticky="nesw")

        # Keyboard
        self.keyboard_frame = keyboard.KeyboardFrame(self)
        self.keyboard_frame.grid(row=1, column=0, columnspan=2)
        self.keyboard_frame.register_key_callback(self.key_pressed)

        # Console log
        console_log_label = ctk.CTkLabel(self, text="Console")
        console_log_label.grid(row=2, column=0, sticky="w")
        self.console_log = ctk.CTkTextbox(self, height=200, font=(None, text_size))
        self.console_log.grid(row=3, column=0, sticky="ew")
        self.console_log.bind("<Return>", self._submit_input)

        # Run and stop buttons
        execution_btns_padding = 1
        execution_btns_frame = ctk.CTkFrame(self)
        execution_btns_frame.grid(row=3, column=1)
        self.run_button = self.create_code_execution_button(
            execution_btns_frame,
            "Run",
            self.run_icon_path,
            self.run_command
        )
        self.run_button.grid(
            row=0,
            column=0,
            padx=execution_btns_padding,
            pady=execution_btns_padding
        )
        self.stop_button = self.create_code_execution_button(
            execution_btns_frame,
            "Stop",
            self.stop_icon_path,
            self.stop_command
        )
        self.stop_button.grid(
            row=1,
            column=0,
            padx=execution_btns_padding,
            pady=execution_btns_padding
        )
        self.enabled_btn_colour = self.run_button.cget("fg_color")
        self.set_execution_buttons_state(run_enabled=True)

        # Keyboard shortcuts
        self.bind("<Control-s>", lambda event: self.save_command())
        self.bind("<Control-o>", self._open_file_handler)
        # Also override widget default ctrl+o bindings
        self.text_box.bind("<Control-o>", self._open_file_handler)
        self.console_log.bind("<Control-o>", self._open_file_handler)

        # Give main code textbox the focus
        self.text_box.focus_set()

    def open_file_command(self):
        """Runs the callback provided for the open file button click"""
        self.open_file_callback()

    def save_as_command(self):
        """Runs the callback provided for the save as button click"""
        self.save_as_callback()

    def save_command(self):
        """Runs the callback provided for the save button click"""
        self.save_callback()

    def run_command(self):
        """Runs the callback provided for the run button click"""
        self.run_callback()

    def stop_command(self):
        """Runs the callback provided for the stop button click"""
        self.stop_callback()

    def register_open_file_callback(self, callback):
        """Registers the new callback for the open file button in the menu"""
        self.open_file_callback = callback

    def register_save_as_callback(self, callback):
        """Registers the new callback for the save as button in the menu"""
        self.save_as_callback = callback

    def register_save_callback(self, callback):
        """Registers the new callback for the save button in the menu"""
        self.save_callback = callback

    def register_run_callback(self, callback):
        """
        Registers the new callback for the run button in the menu, and the lower run
        button
        """
        self.run_callback = callback

    def register_stop_callback(self, callback):
        """Registers the new callback for the stop button"""
        self.stop_callback = callback

    def get_code_window_text(self):
        """Returns the current text in the code window"""
        return self.text_box.get("1.0", "end-1c")

    def set_code_window_text(self, new_text):
        """Sets the code window text"""
        self.text_box.delete("1.0", "end")
        self.text_box.insert("1.0", new_text)

    def set_title(self, file_path=None):
        """Sets the title of the window"""
        full_title = "Rune++ IDE"

        if file_path:
            full_title += f" - {file_path}"

        self.title(full_title)

    def request_save_path(self):
        """Produces a pop-up asking the user for a file path to save to"""
        return tkinter.filedialog.asksaveasfilename(
            defaultextension=".rune",
            filetypes=self.FILE_DIALOG_EXTENSIONS
        )

    def request_open_path(self):
        """Produces a pop-up asking the user for a file path to open"""
        return tkinter.filedialog.askopenfilename(
            filetypes=self.FILE_DIALOG_EXTENSIONS
        )

    def display_error_message(self, error_message):
        """Shows an error message pop-up"""
        MessageBox("Error", error_message)

    def append_to_console(self, text):
        """Appends given text to the console's text using the UI thread"""
        self.after(0, lambda: self._append_to_console_unsafe(text))

    def _append_to_console_unsafe(self, text):
        """
        Appends given text to the console's text - unsafe because this method assumes
        that it is being called on the UI thread
        """
        self.console_log.insert("end", text)
        self.console_log.see("end")

    def _submit_input(self, event):
        """Function to call when enter is pressed in console. Handles user input"""
        self.input_value = self.console_log.get("end-1c linestart", "end-1c lineend") # Last line of console
        self.input_event.set() # Sets the flag to true (thread shouldn't wait any longer)

    def get_input(self, prompt):
        """
        Function to replace the built-in input() function (so that IDE handles input
        rather than terminal)
        """
        self.input_event.clear() # Resets flag to false
        self.append_to_console(f"{prompt}\n")
        self.input_event.wait() # Thread waits in background, until flag is changed

        return self.input_value

    def cancel_pending_input(self):
        """Unblocks any thread waiting on get_input() (e.g. when stop is clicked)"""
        self.input_event.set()

    def clear_console(self):
        """Removes all current text from the console"""
        self.console_log.delete("1.0", "end")

    def key_pressed(self, char):
        """Function to call when a key is pressed on the keyboard"""
        # Get which widget currently has focus
        focussed = self.focus_get()
        
        # Append keyboard keytext to focussed widget
        if focussed is self.text_box._textbox:
            self.text_box.insert("insert", char)
        elif focussed is self.console_log._textbox:
            self.console_log.insert("insert", char)

    def create_code_execution_button(self, master, text, icon_file_path, command):
        """Creates a button to either start or stop the code execution"""
        btn_icon = self.create_button_icon(icon_file_path)
        return ctk.CTkButton(
            master,
            image=btn_icon,
            text=text,
            command=command
        )

    def create_button_icon(self, icon_file_path):
        """Creates a PhotoImage from the given file path, and resizes it"""
        btn_icon = PhotoImage(file=icon_file_path)
        btn_icon = btn_icon.subsample(10, 10)

        return btn_icon

    def set_execution_buttons_state(self, run_enabled):
        """
        Sets the enabled/disabled state of the run/stop buttons. They should always be 
        in opposite states. Also enables/disables the run menu item in the menu bar.
        """
        if run_enabled:
            btn_to_enable = self.run_button
            btn_to_disable = self.stop_button
            enabled_icon_path = self.run_icon_path
            disabled_icon_path = self.stop_icon_grey_path
        else:
            btn_to_enable = self.stop_button
            btn_to_disable = self.run_button
            enabled_icon_path = self.stop_icon_path
            disabled_icon_path = self.run_icon_grey_path

        # Buttons states
        btn_to_enable.configure(state="normal")
        btn_to_disable.configure(state="disabled")
        
        # Buttons icons
        enabled_icon = self.create_button_icon(enabled_icon_path)
        disabled_icon = self.create_button_icon(disabled_icon_path)
        btn_to_enable.configure(image=enabled_icon)
        btn_to_disable.configure(image=disabled_icon)

        # Button colours
        btn_to_enable.configure(fg_color=self.enabled_btn_colour)
        btn_to_disable.configure(fg_color=self.disabled_btn_colour)

        # Menu bar
        self.menu.set_run_enabled(run_enabled)

    def _open_file_handler(self, event):
        """
        Runs the open file command and stops further propagation of event handling 
        i.e. when the user uses the open key shortcut, only the textbox's event binding 
        will run, not the root's as well.
        """
        self.open_file_command()

        # Stops further binding calls
        return "break"

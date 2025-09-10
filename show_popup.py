import tkinter as tk
from tkinter import scrolledtext, ttk, font
import threading
import time
import re
from datetime import datetime

# TODO : Need to enhance color scheme just like IntelliJ idea IDE
# Code generate from ChatGpt

class IntelliJPopup:
    def __init__(self):
        self.root = None
        self.text_area = None
        self.is_running = False

        # IntelliJ IDEA Darcula theme colors
        self.colors = {
            'bg_primary': '#2B2B2B',  # Main background
            'bg_secondary': '#3C3F41',  # Secondary background
            'bg_editor': '#2B2B2B',  # Editor background
            'fg_primary': '#A9B7C6',  # Primary text
            'fg_secondary': '#808080',  # Secondary text
            'accent_blue': '#287BDE',  # Blue accent
            'accent_green': '#6A8759',  # Green (strings/comments)
            'accent_orange': '#CC7832',  # Orange (keywords)
            'accent_purple': '#9876AA',  # Purple (numbers)
            'accent_yellow': '#FFC66D',  # Yellow (methods)
            'accent_red': '#FF6B68',  # Red (errors)
            'selection': '#214283',  # Selection background
            'line_numbers': '#606366',  # Line numbers
            'border': '#323232',  # Border color
            'button_bg': '#4C5052',  # Button background
            'button_hover': '#5C6164'  # Button hover
        }

    def create_popup(self, title="IntelliJ Code Display", width=1000, height=700):
        """Create IntelliJ IDEA style popup window"""
        self.root = tk.Tk()
        self.root.title(title)

        # Make the window responsive
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        # Use 80% of screen width and 70% of screen height for better scaling
        adjusted_width = int(screen_width * 0.8)
        adjusted_height = int(screen_height * 0.7)
        self.root.geometry(f"{adjusted_width}x{adjusted_height}")

        # Allow the window to resize with the screen
        self.root.minsize(int(screen_width * 0.5), int(screen_height * 0.4))  # Minimum size
        self.root.maxsize(screen_width, screen_height)  # Maximum size
        self.root.attributes("-topmost", True)
        self.root.configure(bg=self.colors['bg_primary'])

        # Create main container
        main_container = tk.Frame(self.root, bg=self.colors['bg_primary'])
        main_container.pack(fill='both', expand=True, padx=1, pady=1)

        # Top toolbar (like IntelliJ's toolbar)
        self.create_toolbar(main_container, title)

        # Main editor area
        self.create_editor_area(main_container)

        # Bottom status bar
        self.create_status_bar(main_container)

        # Center window
        self.center_window()
        self.is_running = True
        return self.root


    def create_toolbar(self, parent, title):
        """Create IntelliJ-style toolbar"""
        try:
            toolbar = tk.Frame(parent, bg=self.colors['bg_secondary'], height=40)
            toolbar.pack(fill='x')
            toolbar.pack_propagate(False)

            # Left side - Title and file icon
            left_frame = tk.Frame(toolbar, bg=self.colors['bg_secondary'])
            left_frame.pack(side='left', fill='y', padx=10)

            # File icon - using safer font
            icon_label = tk.Label(
                left_frame,
                text="📄",
                font=('Segoe UI', 14),
                bg=self.colors['bg_secondary'],
                fg=self.colors['fg_primary']
            )
            icon_label.pack(side='left', pady=8, padx=(0, 5))

            # Title with fallback font
            title_font = ('JetBrains Mono', 11, 'bold')
            if not font.Font(font=title_font).actual()['family']:
                title_font = ('TkDefaultFont', 11, 'bold')

            title_label = tk.Label(
                left_frame,
                text=title,
                font=title_font,
                bg=self.colors['bg_secondary'],
                fg=self.colors['fg_primary']
            )
            title_label.pack(side='left', pady=8)

            # Right side - Controls
            right_frame = tk.Frame(toolbar, bg=self.colors['bg_secondary'])
            right_frame.pack(side='right', fill='y', padx=10)

            # Format selector
            format_font = ('JetBrains Mono', 9)
            if not font.Font(font=format_font).actual()['family']:
                format_font = ('TkDefaultFont', 9)

            format_label = tk.Label(
                right_frame,
                text="Format:",
                font=format_font,
                bg=self.colors['bg_secondary'],
                fg=self.colors['fg_secondary']
            )
            format_label.pack(side='left', pady=12, padx=(0, 5))

            self.format_var = tk.StringVar(value="Auto")
            format_combo = ttk.Combobox(
                right_frame,
                textvariable=self.format_var,
                values=["Auto", "Java", "Python", "JavaScript", "JSON", "XML", "Plain"],
                width=10,
                font=format_font,
                state="readonly"
            )

            # Style configuration with fallback
            style = ttk.Style()
            style.theme_use('clam')  # Use a theme that supports customization

            try:
                style.configure('TCombobox',
                                fieldbackground=self.colors['bg_editor'],
                                background=self.colors['button_bg'],
                                foreground=self.colors['fg_primary']
                                )
            except tk.TclError:
                # Fallback basic styling
                style.configure('TCombobox',
                                background=self.colors['button_bg'],
                                foreground=self.colors['fg_primary']
                                )

            format_combo.pack(side='left', pady=8, padx=(0, 10))

        except Exception as e:
            print(f"Error creating toolbar: {e}")
            raise  # Re-raise the exception to see traceback

    def create_editor_area(self, parent):
        """Create the main editor area with line numbers"""
        editor_frame = tk.Frame(parent, bg=self.colors['bg_primary'])
        editor_frame.pack(fill='both', expand=True, padx=5, pady=2)

        # Container for line numbers and text
        text_container = tk.Frame(editor_frame, bg=self.colors['bg_editor'])
        text_container.pack(fill='both', expand=True)

        # Line numbers frame
        self.line_frame = tk.Frame(text_container, bg=self.colors['bg_editor'], width=50)
        self.line_frame.pack(side='left', fill='y')
        self.line_frame.pack_propagate(False)

        # Line numbers text widget
        self.line_numbers = tk.Text(
            self.line_frame,
            width=4,
            padx=5,
            pady=15,
            font=('JetBrains Mono', 10),
            bg=self.colors['bg_editor'],
            fg=self.colors['line_numbers'],
            bd=0,
            state='disabled',
            wrap='none',
            cursor='arrow'
        )
        self.line_numbers.pack(fill='both', expand=True)

        # Separator line
        separator = tk.Frame(text_container, bg=self.colors['border'], width=1)
        separator.pack(side='left', fill='y')

        # Main text area
        self.text_area = scrolledtext.ScrolledText(
            text_container,
            wrap=tk.NONE,  # No word wrap for code
            font=('JetBrains Mono', 11),
            bg=self.colors['bg_editor'],
            fg=self.colors['fg_primary'],
            insertbackground=self.colors['fg_primary'],
            selectbackground=self.colors['selection'],
            selectforeground='white',
            relief='flat',
            borderwidth=0,
            padx=15,
            pady=15,
            tabs='4c',  # 4-character tabs
            height=20  # Set a reasonable default height
        )
        self.text_area.pack(side='left', fill='both', expand=True)

        # Configure scrollbars
        self.text_area.vbar.config(
            bg=self.colors['bg_secondary'],
            troughcolor=self.colors['bg_primary'],
            borderwidth=0
        )

        # Bind scroll events to sync line numbers
        self.text_area.bind('<KeyRelease>', self.update_line_numbers)
        self.text_area.bind('<Button-1>', self.update_line_numbers)
        self.text_area.bind('<MouseWheel>', self.on_mousewheel)

        # Configure syntax highlighting tags
        self.setup_syntax_highlighting()

        # Initially disabled for display
        self.text_area.configure(state='disabled')


    def create_status_bar(self, parent):
        """Create IntelliJ-style status bar"""
        status_frame = tk.Frame(parent, bg=self.colors['bg_secondary'], height=25)
        status_frame.pack(fill='x', side='bottom')
        status_frame.pack_propagate(False)

        # Left status info
        left_status = tk.Frame(status_frame, bg=self.colors['bg_secondary'])
        left_status.pack(side='left', fill='y')

        self.status_label = tk.Label(
            left_status,
            text="● Ready",
            font=('JetBrains Mono', 9),
            bg=self.colors['bg_secondary'],
            fg=self.colors['accent_green']
        )
        self.status_label.pack(side='left', padx=10, pady=3)

        # Right status info
        right_status = tk.Frame(status_frame, bg=self.colors['bg_secondary'])
        right_status.pack(side='right', fill='y')

        # Line/Column indicator
        self.position_label = tk.Label(
            right_status,
            text="Ln 1, Col 1",
            font=('JetBrains Mono', 9),
            bg=self.colors['bg_secondary'],
            fg=self.colors['fg_secondary']
        )
        self.position_label.pack(side='right', padx=10, pady=3)

        # Controls
        control_frame = tk.Frame(status_frame, bg=self.colors['bg_secondary'])
        control_frame.pack(side='right', fill='y', padx=10)

        # Auto-scroll toggle
        self.auto_scroll_var = tk.BooleanVar(value=True)
        auto_scroll_check = tk.Checkbutton(
            control_frame,
            text="Auto-scroll",
            variable=self.auto_scroll_var,
            font=('JetBrains Mono', 8),
            fg=self.colors['fg_secondary'],
            bg=self.colors['bg_secondary'],
            activebackground=self.colors['bg_secondary'],
            selectcolor=self.colors['button_bg'],
            bd=0
        )
        auto_scroll_check.pack(side='right', pady=3, padx=5)

        # Clear button
        clear_btn = tk.Button(
            control_frame,
            text="Clear",
            font=('JetBrains Mono', 8),
            bg=self.colors['button_bg'],
            fg=self.colors['fg_primary'],
            activebackground=self.colors['button_hover'],
            relief='flat',
            padx=8,
            pady=2,
            command=self.clear_text
        )
        clear_btn.pack(side='right', pady=3, padx=2)

        # Close button
        close_btn = tk.Button(
            control_frame,
            text="✕",
            font=('JetBrains Mono', 10, 'bold'),
            bg=self.colors['accent_red'],
            fg='white',
            activebackground='#FF5555',
            relief='flat',
            padx=8,
            pady=2,
            command=self.close_popup
        )
        close_btn.pack(side='right', pady=3, padx=2)

    def setup_syntax_highlighting(self):
        """Configure syntax highlighting tags"""
        # Keywords (orange)
        self.text_area.tag_configure("keyword", foreground=self.colors['accent_orange'],
                                     font=('JetBrains Mono', 11, 'bold'))

        # Strings (green)
        self.text_area.tag_configure("string", foreground=self.colors['accent_green'])

        # Comments (green, italic)
        self.text_area.tag_configure("comment", foreground=self.colors['accent_green'],
                                     font=('JetBrains Mono', 11, 'italic'))

        # Numbers (purple)
        self.text_area.tag_configure("number", foreground=self.colors['accent_purple'])

        # Functions/Methods (yellow)
        self.text_area.tag_configure("function", foreground=self.colors['accent_yellow'])

        # Classes (yellow)
        self.text_area.tag_configure("class", foreground=self.colors['accent_yellow'],
                                     font=('JetBrains Mono', 11, 'bold'))

        # Operators (white)
        self.text_area.tag_configure("operator", foreground='white')

        # Errors (red)
        self.text_area.tag_configure("error", foreground=self.colors['accent_red'], font=('JetBrains Mono', 11, 'bold'))

        # JSON keys (blue)
        self.text_area.tag_configure("json_key", foreground=self.colors['accent_blue'])

    def apply_syntax_highlighting(self, content):
        """Apply syntax highlighting based on content format"""
        self.text_area.configure(state='normal')

        # Clear existing tags
        for tag in ["keyword", "string", "comment", "number", "function", "class", "operator", "error", "json_key"]:
            self.text_area.tag_remove(tag, "1.0", tk.END)

        format_type = self.format_var.get().lower()

        if format_type == "auto":
            format_type = self.detect_format(content)

        if format_type == "java":
            self.highlight_java(content)
        elif format_type == "python":
            self.highlight_python(content)
        elif format_type == "javascript":
            self.highlight_javascript(content)
        elif format_type == "json":
            self.highlight_json(content)
        elif format_type == "xml":
            self.highlight_xml(content)

        self.text_area.configure(state='disabled')

    def detect_format(self, content):
        """Auto-detect content format"""
        if content.strip().startswith('{') or content.strip().startswith('['):
            return "json"
        elif 'public class' in content or 'import java' in content:
            return "java"
        elif 'def ' in content or 'import ' in content and 'from ' in content:
            return "python"
        elif 'function ' in content or 'var ' in content or 'let ' in content:
            return "javascript"
        elif content.strip().startswith('<'):
            return "xml"
        return "plain"

    def highlight_java(self, content):
        """Apply Java syntax highlighting"""
        keywords = ['public', 'private', 'protected', 'static', 'final', 'class', 'interface',
                    'extends', 'implements', 'import', 'package', 'if', 'else', 'for', 'while',
                    'do', 'switch', 'case', 'break', 'continue', 'return', 'new', 'this', 'super',
                    'try', 'catch', 'throw', 'throws', 'void', 'int', 'String', 'boolean', 'double']

        self.highlight_patterns(content, [
            (r'\b(' + '|'.join(keywords) + r')\b', "keyword"),  # Keywords like try, catch, void
            (r'"[^"]*"', "string"),  # Double-quoted strings
            (r"'[^']*'", "string"),  # Single-quoted strings
            (r'//.*$', "comment", re.MULTILINE),  # Single-line comments
            (r'/\*.*?\*/', "comment", re.DOTALL),  # Multi-line comments
            (r'\b\d+\.?\d*\b', "number"),  # Numbers
            (r'\b[A-Z][a-zA-Z0-9_]*\b(?!\s*\()', "class"),  # Classes (avoid matching method calls)
            (r'\b[a-z][a-zA-Z0-9_]*\s*\(', "function"),  # Methods/functions
            (r'[=+\-*/><!&|]+', "operator"),  # Operators
            (r'Invalid.*', "error") ]) # Highlight "Invalid" for errors

    def highlight_python(self, content):
        """Apply Python syntax highlighting"""
        keywords = ['def', 'class', 'if', 'elif', 'else', 'for', 'while', 'try', 'except',
                    'finally', 'import', 'from', 'as', 'return', 'break', 'continue', 'pass',
                    'and', 'or', 'not', 'in', 'is', 'None', 'True', 'False']

        self.highlight_patterns(content, [
            (r'\b(' + '|'.join(keywords) + r')\b', "keyword"),
            (r'"[^"]*"', "string"),
            (r"'[^']*'", "string"),
            (r'#.*', "comment"),
            (r'\b\d+\.?\d*\b', "number"),
            (r'\bclass\s+([A-Za-z_][A-Za-z0-9_]*)', "class"),
            (r'\bdef\s+([a-zA-Z_][a-zA-Z0-9_]*)', "function")
        ])

    def highlight_json(self, content):
        """Apply JSON syntax highlighting"""
        self.highlight_patterns(content, [
            (r'"[^"]*"\s*:', "json_key"),
            (r'"[^"]*"', "string"),
            (r'\b(true|false|null)\b', "keyword"),
            (r'\b\d+\.?\d*\b', "number")
        ])

    def highlight_patterns(self, content, patterns):
        """Apply highlighting patterns to text"""
        for item in patterns:
            if len(item) == 2:
                pattern, tag = item
                flags = 0
            elif len(item) == 3:
                pattern, tag, flags = item
            else:
                continue  # invalid pattern format

            for match in re.finditer(pattern, content, flags):
                start_line = content[:match.start()].count('\n') + 1
                start_col = match.start() - content.rfind('\n', 0, match.start()) - 1
                end_line = content[:match.end()].count('\n') + 1
                end_col = match.end() - content.rfind('\n', 0, match.end()) - 1

                self.text_area.tag_add(tag, f"{start_line}.{start_col}", f"{end_line}.{end_col}")

    def update_line_numbers(self, event=None):
        """Update line numbers display"""
        if not self.line_numbers:
            return

        # Get total lines
        total_lines = int(self.text_area.index('end-1c').split('.')[0])

        # Generate line numbers
        line_numbers_text = '\n'.join(str(i) for i in range(1, total_lines + 1))

        # Update line numbers
        self.line_numbers.configure(state='normal')
        self.line_numbers.delete('1.0', tk.END)
        self.line_numbers.insert('1.0', line_numbers_text)
        self.line_numbers.configure(state='disabled')

        # Update position indicator
        try:
            cursor_pos = self.text_area.index(tk.INSERT)
            line, col = cursor_pos.split('.')
            self.position_label.config(text=f"Ln {line}, Col {int(col) + 1}")
        except:
            pass

    def on_mousewheel(self, event):
        """Sync scrolling between text area and line numbers"""
        self.line_numbers.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def center_window(self):
        """Center window on screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def add_message(self, message, timestamp=True, format_code=True):
        """Add formatted message with syntax highlighting"""
        if not self.is_running or not self.text_area:
            return

        def update_text():
            self.text_area.configure(state='normal')

            if timestamp:
                current_time = datetime.now().strftime("%H:%M:%S")
                formatted_message = f"// [{current_time}]\n{message}\n\n"
            else:
                formatted_message = message + "\n"

            self.text_area.insert(tk.END, formatted_message)

            if format_code:
                # Apply syntax highlighting to the entire content
                content = self.text_area.get("1.0", tk.END)
                self.apply_syntax_highlighting(content)

            # Update line numbers
            self.update_line_numbers()

            # Auto-scroll if enabled
            if self.auto_scroll_var.get():
                self.text_area.see(tk.END)

            self.text_area.configure(state='disabled')

        if self.root:
            self.root.after(0, update_text)

    def clear_text(self):
        """Clear all text"""
        if self.text_area:
            self.text_area.configure(state='normal')
            self.text_area.delete(1.0, tk.END)
            self.text_area.configure(state='disabled')
            self.update_line_numbers()

    def close_popup(self):
        """Close popup"""
        self.is_running = False
        if self.root:
            self.root.quit()
            self.root.destroy()

    def update_status(self, status_text, color=None):
        """Update status indicator"""
        if color is None:
            color = self.colors['accent_green']
        if self.status_label:
            self.status_label.config(text=f"● {status_text}", fg=color)


# FIXED: Enhanced functions with proper error handling
def show_message(message, title="IntelliJ Code Display", width=1000, height=700, real_time=False):
    """Show IntelliJ IDEA style popup"""
    try:
        popup = IntelliJPopup()
        root = popup.create_popup(title, width, height)

        if real_time:
            popup.add_message(message)
            return popup
        else:
            # FIXED: Add message first, then update status and start mainloop
            popup.add_message(message, timestamp=False)
            popup.update_status("Ready", popup.colors['accent_blue'])

            # FIXED: Ensure the window is properly displayed before mainloop
            root.update()
            root.deiconify()  # Make sure window is visible
            root.lift()  # Bring to front
            root.focus_force()  # Force focus

            root.mainloop()

    except Exception as e:
        print(f"Error creating popup: {e}")
        # Fallback to simple message
        import tkinter.messagebox as msgbox
        msgbox.showinfo(title, message)


# Demo functions
def demo_java_code():
    """Demo with Java code"""
    java_code = '''public class HelloWorld {
    private static final String MESSAGE = "Hello, World!";

    public static void main(String[] args) {
        // Print greeting message
        System.out.println(MESSAGE);

        /* Multi-line comment
           demonstrating syntax highlighting */
        for (int i = 0; i < 10; i++) {
            processData(i);
        }
    }

    private static void processData(int value) {
        if (value % 2 == 0) {
            System.out.println("Even number: " + value);
        } else {
            System.out.println("Odd number: " + value);
        }
    }
}'''

    show_message(java_code, "Java Code Example")


def demo_python_code():
    """Demo with Python code"""
    python_code = '''import json
from datetime import datetime

class DataProcessor:
    def __init__(self, data_source):
        self.data_source = data_source
        self.processed_data = []

    def process_data(self):
        """Process data with error handling"""
        try:
            # Read and process data
            for item in self.data_source:
                if self.validate_item(item):
                    processed_item = self.transform_item(item)
                    self.processed_data.append(processed_item)
        except Exception as e:
            print(f"Error processing data: {e}")

    def validate_item(self, item):
        return item is not None and len(item) > 0

    def transform_item(self, item):
        return {
            'data': item,
            'timestamp': datetime.now().isoformat(),
            'processed': True
        }

# Usage example
processor = DataProcessor(['item1', 'item2', 'item3'])
processor.process_data()
print(json.dumps(processor.processed_data, indent=2))'''

    show_message(python_code, "Python Code Example")


def demo_real_time_coding():
    """Demo real-time code updates"""
    popup = show_message("// Starting code generation...", "Real-time Coding Demo", real_time=True)

    def simulate_coding():
        code_snippets = [
            "public class RealTimeDemo {",
            "    private String status = \"initializing\";",
            "    \n    public void start() {",
            "        // Beginning process",
            "        System.out.println(\"Starting demo...\");",
            "        processData();",
            "    }",
            "    \n    private void processData() {",
            "        for (int i = 0; i < 5; i++) {",
            "            System.out.println(\"Processing: \" + i);",
            "        }",
            "    }",
            "}"
        ]

        for i, snippet in enumerate(code_snippets):
            time.sleep(1.5)
            if popup.is_running:
                popup.add_message(snippet, timestamp=False)
                popup.update_status(f"Coding... ({i + 1}/{len(code_snippets)})", popup.colors['accent_orange'])
            else:
                break

        if popup.is_running:
            popup.update_status("Code Complete", popup.colors['accent_green'])

    threading.Thread(target=simulate_coding, daemon=True).start()
    popup.root.mainloop()


if __name__ == "__main__":
    # Demo Java code
    demo_java_code()
    demo_python_code()
    demo_real_time_coding()

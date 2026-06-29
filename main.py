import os
import sys
import tkinter as tk

# Ensure the parent directory is in sys.path so 'ai_search_lab' can be imported as a package
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai_search_lab.ui import ComplexSearchLabUI


def launch_app():
    root = tk.Tk()
    app = ComplexSearchLabUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_app()

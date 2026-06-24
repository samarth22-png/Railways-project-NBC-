import sys
import os

# Put root folder in path so it can import main.py
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from main import main

if __name__ == "__main__":
    main()

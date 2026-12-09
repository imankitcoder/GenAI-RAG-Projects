import re
import os
import string

class TextNormalization:
    def __init__(self,txt):
        self.text=txt
        self.tokens=[]

    def text_extraction(self):
        path= str(self.text)
        if os.path.isfile(path)
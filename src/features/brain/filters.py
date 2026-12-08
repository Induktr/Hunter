import re

class ContentFilter:
    STOP_WORDS = [
        r"casino", r"crypto", r"sales", r"gambling", r"office",
        r"казино", r"крипта", r"продажи", r"гемблинг", r"офис",
        r"middle", r"senior", r"lead", r"architect", r"staff", r"principal",
        r"мидл", r"сеньор", r"тимлид"
    ]
    
    KEY_WORDS = [
      r"Middle", r"Intern", r"Senior", r"Lead", r"Company", r"CTO", r"Founder", r"Creator", r"Business", r"Tech", r"Tech Leader", 
      r"React", r"Frontend", r"JS", r"Typescript", r"Next.js", r"Vite", r"Tailwind"
    ]

    @classmethod
    def check(cls, text: str) -> bool:
        if not text:
            return False
            
        text_lower = text.lower()

        for stop_word in cls.STOP_WORDS:
            if re.search(stop_word, text_lower):
                return False

        found_key = False
        for key_word in cls.KEY_WORDS:
            if re.search(key_word, text_lower):
                found_key = True
                break
        
        if not found_key:
            return False

        return True

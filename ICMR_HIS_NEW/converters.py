# ICMR_HIS_NEW/converters.py

class HashidIdConverter:
    regex = '[a-zA-Z0-9]{1,}'
    SECRET_SALT = 987654321

    def to_python(self, value):
        # If it is a raw digit string, resolve it directly (backward compatibility for JS calls)
        if value.isdigit():
            return int(value)

        # Decode the obfuscated base62 string
        ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        BASE = len(ALPHABET)
        val = 0
        try:
            for char in value:
                val = val * BASE + ALPHABET.index(char)
        except (ValueError, IndexError):
            raise ValueError("Invalid encoded ID")
        
        # Reverse the XOR shift
        val = val ^ self.SECRET_SALT
        
        # Reverse the linear congruential multiplier (mod 2^31)
        val_mod = (val - 12345) & 0x7FFFFFFF
        num = (val_mod * 1857678181) & 0x7FFFFFFF
        
        if num <= 0:
            raise ValueError("Invalid decoded ID")
        return num

    def to_url(self, value):
        try:
            num = int(value)
        except (TypeError, ValueError):
            return str(value)
            
        if num <= 0:
            return str(value)
            
        # Obfuscate using non-sequential mapping
        val = ((num * 1103515245) + 12345) & 0x7FFFFFFF
        val = val ^ self.SECRET_SALT
        
        # Convert to base62
        ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
        BASE = len(ALPHABET)
        if val == 0:
            return ALPHABET[0]
        arr = []
        while val:
            val, rem = divmod(val, BASE)
            arr.append(ALPHABET[rem])
        return "".join(reversed(arr))

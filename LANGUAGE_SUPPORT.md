# 🌐 Multilingual Language Support Documentation

## Overview

The Chennai Metro Ticket Booking System supports **4 languages** with comprehensive natural language understanding:

1. **Tamil** (தமிழ்)
2. **Telugu** (తెలుగు)
3. **Hindi** (हिंदी)
4. **English**

Plus mixed language support: **Tanglish**, **Tenglish**, **Hinglish**

---

## Language Coverage

### 1. Tamil Support

**Numbers (30+ variations):**
- Standard: onnu, rendu, moonu, naalu, aanju
- Slang: oru, oka, rend, moon, naal, ain
- Script: ஒன்று, இரண்டு, மூன்று, நான்கு, ஐந்து

**From Keywords (35+ variations):**
- la irunthu, lerunthu, il irunthu
- la irundu, ilirundu, layirunthu
- Script: லிருந்து, இல் இருந்து, ல இருந்து

**To Keywords (25+ variations):**
- ku, kku, poitu, poyi, varai
- ukku, kki, poytu, varaikkum
- Script: க்கு, கு, போய், வரை

**Action Words (20+ variations):**
- kudu, kudunga, thaanga, thaa
- venum, venuma, kidaikuma
- Script: குடு, குடுங்க, வேணும்

**Example Phrases:**
- "vadapalani la irunthu alandur ku rendu ticket kudu"
- "airport irundu ashok nagar ku moonu ticket kudunga"
- "koyambedu lerunthu cmbt ku onnu ticket venum"

---

### 2. Telugu Support

**Numbers (25+ variations):**
- Standard: okati, rendu, moodu, nalugu, aidu
- Slang: oka, okka, rend, mood, nalg, aid
- Script: ఒకటి, రెండు, మూడు, నాలుగు, ఐదు

**From Keywords (30+ variations):**
- nunchi, nundi, nundhi, lonchi
- lo nundi, lo nunchi, nchi, ndi
- Script: నుంచి, నుండి, లోంచి, లో నుండి

**To Keywords (20+ variations):**
- ki, ku, varaku, daaka
- ki velli, ku velli, kee, koo
- Script: కి, కు, వరకు, దాకా, వెళ్లి

**Action Words (15+ variations):**
- ivvu, ivvandi, iyyandi
- kavali, cheyandi, cheyyandi, book
- Script: ఇవ్వు, ఇవ్వండి, కావాలి, చేయండి

**Example Phrases:**
- "ashok pillar nunchi cmbt ku oka ticket book cheyandi"
- "airport nundi vadapalani ki rendu ticket ivvandi"
- "koyambedu lonchi alandur ku moodu ticket kavali"

---

### 3. Hindi Support (NEW!)

**Numbers (25+ variations):**
- Standard: ek, do, teen, char, panch
- Colloquial: ekk, dou, tin, chaar, paanch
- Script: एक, दो, तीन, चार, पांच

**From Keywords (30+ variations):**
- se, say, sey
- se lekar, se leke, se lekr
- se nikaal ke, se nikal ke
- se start karke, se chalu, se shuru
- Script: से, से लेकर, से निकाल के, से शुरू

**To Keywords (25+ variations):**
- tak, takk, taak
- ko, koo
- ke liye, ke paas
- jaana hai, jaana, jana
- pahunchna, pahunchna hai
- Script: तक, को, के लिए, जाना, पहुंचना

**Action Words (30+ variations):**
- dena, dedo, de do, dijiye, dijie
- chahiye, chahie, chaiye, chaye
- karna, karo, kar do, kijiye
- book karo, book karna, book kar do
- milega, mil jayega, mil jaega
- Script: देना, दे दो, दीजिये, चाहिए, करना, बुक करो

**Example Phrases:**
- "airport se vadapalani tak ek ticket dijiye"
- "koyambedu se alandur tak do ticket chahiye"
- "ashok nagar se cmbt ko teen ticket dena"
- "guindy se airport tak char ticket book karo"

---

### 4. English Support

**Numbers:**
- one, two, three, four, five
- Variations: won, too, tree, for, fiv

**From Keywords:**
- from, frm, form, fro

**To Keywords:**
- to, too, tu, towards, toward

**Action Words:**
- give, get, book, reserve
- want, need, please

**Example Phrases:**
- "book 2 tickets from airport to vadapalani"
- "from koyambedu to alandur 3 tickets please"
- "give me one ticket from guindy to airport"

---

## Mixed Language Support (Code-Mixing)

### Tanglish (Tamil + English)
- "rendu ticket from airport to guindy"
- "vadapalani la irunthu alandur to 2 tickets"
- "book pannu airport ku vadapalani from"

### Tenglish (Telugu + English)
- "oka ticket from airport to vadapalani"
- "ashok pillar nunchi cmbt to 2 tickets book"
- "rendu tickets airport nundi guindy ki"

### Hinglish (Hindi + English)
- "ek ticket from airport to vadapalani"
- "airport se alandur tak 2 tickets book karo"
- "do ticket vadapalani se guindy to"

### Triple Mix (Tamil + Telugu + English)
- "rendu ticket airport nunchi vadapalani to"
- "oka ticket vadapalani la irunthu guindy tak"

---

## Script Normalization

The system automatically converts native scripts to romanized text:

### Tamil Script → Romanized
- லிருந்து → la irunthu
- க்கு → ku
- டிக்கெட் → ticket
- ஒன்று → onnu
- இரண்டு → rendu

### Telugu Script → Romanized
- నుంచి → nunchi
- కి → ki
- టికెట్ → ticket
- ఒకటి → okati
- రెండు → rendu

### Devanagari Script → Romanized
- से → se
- तक → tak
- टिकट → ticket
- एक → ek
- दो → do

---

## Word Order Flexibility

The NLU engine handles multiple word orders:

1. **Standard**: `[FROM] [FROM_KW] [TO] [TO_KW] [COUNT] ticket`
   - "vadapalani la irunthu alandur ku rendu ticket"

2. **Number First**: `[COUNT] ticket [FROM] [FROM_KW] [TO] [TO_KW]`
   - "rendu ticket vadapalani la irunthu alandur ku"

3. **Number Last**: `[FROM] [FROM_KW] [TO] [TO_KW] ticket [COUNT]`
   - "vadapalani la irunthu alandur ku ticket rendu"

4. **Mixed Order**: Various combinations with action words
   - "vadapalani se alandur tak ek ticket dijiye"

---

## Station Name Handling

### Fuzzy Matching
- Threshold: 65% similarity
- Handles typos, accents, variations
- Case-insensitive

### Station Aliases
- "Ashok Pillar" → "Ashok Nagar"
- "Chennai Airport" → "Airport"
- "Central" → "Chennai Central"
- "Koyembedu" → "Koyambedu" (spelling correction)

### Examples
- "ashok pillar" ✅ → Ashok Nagar
- "CMBT" ✅ → CMBT
- "airport" ✅ → Airport
- "vadapalani" ✅ → Vadapalani

---

## Language Detection

The system uses **implicit language detection** through keyword matching:
- No explicit language selection needed
- Automatically identifies language from keywords
- Supports seamless code-mixing
- Handles script normalization transparently

---

## Testing Examples

### Tamil
```
"vadapalani la irunthu alandur ku rendu ticket kudu"
✅ From: Vadapalani, To: Alandur, Count: 2
```

### Telugu
```
"ashok pillar nunchi cmbt ku oka ticket book cheyandi"
✅ From: Ashok Nagar, To: CMBT, Count: 1
```

### Hindi
```
"airport se vadapalani tak ek ticket dijiye"
✅ From: Airport, To: Vadapalani, Count: 1
```

### Hinglish
```
"koyambedu se alandur tak do ticket chahiye"
✅ From: Koyambedu, To: Alandur, Count: 2
```

### English
```
"book 3 tickets from guindy to airport"
✅ From: Guindy, To: Airport, Count: 3
```

### Mixed
```
"rendu ticket airport se guindy tak"
✅ From: Airport, To: Guindy, Count: 2
```

---

## Implementation Details

### NLU Engine (`nlu.py`)
- 400+ lines of code
- 150+ keyword variations per language
- 4 number dictionaries (Tamil, Telugu, Hindi, English)
- 3 keyword categories (FROM, TO, ACTION)
- Regex pattern matching with 4 different patterns
- Script normalization for 3 scripts
- Fuzzy station matching with RapidFuzz

### Performance
- Average processing time: 100-200ms
- Success rate: ~95% for clear audio
- Supports 1-5 tickets per booking
- Handles 54 Chennai Metro stations

---

## Future Enhancements

### Planned Languages
- Kannada (ಕನ್ನಡ)
- Malayalam (മലയാളം)
- Bengali (বাংলা)
- Marathi (मराठी)

### Planned Features
- Voice response in user's language (TTS)
- Language preference saving
- Regional dialect support
- More station aliases
- Phonetic matching improvements

---

## Technical Notes

### Dependencies
- `rapidfuzz` - Fuzzy string matching
- `re` - Regular expressions
- Python 3.10+ - Unicode support

### Character Ranges
- Tamil: U+0B80 to U+0BFF
- Telugu: U+0C00 to U+0C7F
- Devanagari (Hindi): U+0900 to U+097F

### Logging
All language processing is logged for debugging:
- Original transcript
- Normalized transcript
- Extracted components
- Matched stations
- Final booking details

---

**Last Updated:** April 2026
**Version:** 2.0 (with Hindi support)

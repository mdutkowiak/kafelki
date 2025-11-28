# GitHub Setup - Kafelki Helper

## Krok 1: Instalacja Git

Git nie jest zainstalowany w Twoim systemie. Musisz go zainstalować:

1. **Pobierz Git dla Windows:**
   - Link: https://git-scm.com/download/win
   - Wybierz "64-bit Git for Windows Setup"

2. **Instalacja:**
   - Uruchom pobrany instalator
   - Użyj domyślnych ustawień (klikaj "Next")
   - Zaznacz opcję "Use Git from the Windows Command Prompt"

3. **Po instalacji:**
   - Zrestartuj PowerShell lub CMD
   - Sprawdź instalację: `git --version`

## Krok 2: Konfiguracja Git (po instalacji)

Uruchom poniższe komendy w PowerShell w folderze projektu:

```powershell
cd "c:\Users\maciej.dutkowiak\Desktop\Kafelki helper"

# Inicjalizacja repozytorium
git init

# Konfiguracja użytkownika
git config user.name "Maciej Dutkowiak"
git config user.email "twoj.email@example.com"  # Wpisz swój email GitHub

# Dodaj pliki
git add .

# Pierwszy commit
git commit -m "Initial commit - Kafelki Helper v1.0.0"

# Tag wersji
git tag -a v1.0.0 -m "Version 1.0.0 - Initial release"
```

## Krok 3: Utworzenie repozytorium na GitHub

1. **Zaloguj się na GitHub:** https://github.com/login
2. **Utwórz nowe repo:**
   - Kliknij "+" w prawym górnym rogu → "New repository"
   - Nazwa: `kafelki-helper`
   - Opis: "Kafelki Helper - Modern tile management tool"
   - Wybierz: **Private** lub **Public** (według preferencji)
   - **NIE zaznaczaj** "Initialize with README"
   - Kliknij "Create repository"

## Krok 4: Połączenie z GitHub

Po utworzeniu repo na GitHub, uruchom:

```powershell
# Dodaj remote
git remote add origin https://github.com/mdutkowiak/kafelki-helper.git

# Wypchnij kod
git push -u origin main

# Wypchnij tagi
git push --tags
```

## Krok 5: Autoryzacja GitHub

Przy pierwszym `git push` GitHub poprosi o autoryzację:

**Opcja A: Personal Access Token (zalecane)**
1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. "Generate new token (classic)"
3. Zaznacz: `repo` (pełny dostęp do repozytoriów)
4. Skopiuj wygenerowany token
5. Użyj tokenu jako hasła przy `git push`

**Opcja B: GitHub Desktop**
- Zainstaluj GitHub Desktop: https://desktop.github.com/
- Autoryzuj się przez aplikację
- Dodaj lokalne repo przez interface

## Gotowe!

Po wykonaniu tych kroków Twój kod będzie na GitHub i gotowy do auto-updatera.

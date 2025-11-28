# Instrukcja Uruchamiania Kafelki Helper

## Wersja Portable (Zalecana)

**Lokalizacja:** `dist\KafelkiHelper\KafelkiHelper.exe`

1. Skopiuj cały folder `dist\KafelkiHelper` w wybrane miejsce
2. Uruchom `KafelkiHelper.exe`
3. Foldery `input`, `output`, `assets` oraz pliki konfiguracyjne zostaną utworzone automatycznie

**Zalety:**
- ✅ Mniejszy rozmiar (~5.6 MB + biblioteki)
- ✅ Łatwiejsze aktualizacje
- ✅ Wszystkie zależności w folderze `_internal`

## Wersja Standalone

**Lokalizacja:** `dist\Kafelki Helper.exe`

1. Skopiuj plik `Kafelki Helper.exe` w wybrane miejsce
2. Uruchom aplikację
3. Wszystko jest zawarte w jednym pliku

**Charakterystyka:**
- ✅ Jeden plik (~227 MB)
- ⚠️ Wolniejsze uruchamianie (rozpakowywanie do temp)
- ⚠️ Większy rozmiar

## Struktura Folderów Roboczych

Po pierwszym uruchomieniu aplikacja utworzy:
```
KafelkiHelper/
├── config.json          # Konfiguracja
├── ocr_cache.json       # Cache OCR
├── app_log.txt          # Logi
├── input/               # Pliki wejściowe do zmiany nazwy
├── output/              # Przetworzone pliki
└── assets/              # Ikona aplikacji (opcjonalnie)
```

## Wymagania

- **System operacyjny:** Windows 10/11 (64-bit)
- **Pamięć RAM:** Min. 4 GB (zalecane 8 GB dla OCR)
- **Miejsce na dysku:** ~500 MB

## Uwagi

1. **Pierwsze uruchomienie OCR** może potrwać dłużej (pobieranie modeli)
2. **Antywirus:** Może wymagać potwierdzenia (fałszywe pozytywne)
3. **Konfiguracja:** Edytuj `config.json` aby zmienić ścieżki folderów

## Pomoc Techniczna

W razie problemów sprawdź plik `app_log.txt` - zawiera szczegółowe informacje o błędach.

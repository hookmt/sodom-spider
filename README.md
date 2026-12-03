# Spider: ESPHome network audio player

## Twoja muzyka w domu, pod kontrolą Home Assistanta

Spider to sieciowy odtwarzacz muzyki współpracujący z Home Assistantem i Music Assistantem. Podłącz go do aktywnych głośników lub wzmacniacza, a muzyka i internetowe radio mogą grać jako część Twojego inteligentnego domu.

Możesz sterować odtwarzaniem przez Music Assistanta, z Home Assistanta lub za pomocą odpowiednio skonfigurowanego asystenta głosowego. Dzięki wtyczce Spotify Connect w Music Assistancie Spider może też pojawić się na liście urządzeń w aplikacji Spotify.

Przetwornik cyfrowo-analogowy PCM5102A dostarcza sygnał stereo do Twojego sprzętu audio. W instalacji autora Spider zapewnia bardzo dobrą jakość dźwięku. Music Assistant może przesyłać do Spidera dźwięk w bezstratnym formacie FLAC; jakość końcowa zależy od źródła, ustawień i całej drogi odtwarzania. Spotify Lossless wymaga zgodnego konta, nagrania i konfiguracji, a bezstratnego przesyłu w całym torze Spidera nie potwierdzono.

## Your music at home, controlled through Home Assistant

Spider is a network music player that works with Home Assistant and Music Assistant. Connect it to powered speakers or an amplifier to enjoy music and internet radio as part of your smart home.

Control playback from Music Assistant, Home Assistant or a suitably configured voice assistant. With Music Assistant's Spotify Connect plugin, Spider can also appear in the Spotify app's device list.

The PCM5102A digital-to-analog converter supplies a stereo signal to your audio equipment. In the author's setup, Spider delivers very good sound. Music Assistant can send audio to Spider in the lossless FLAC format; the final quality depends on the source, settings and entire playback chain. Spotify Lossless requires a compatible account, track and configuration; lossless delivery throughout Spider's full audio path has not been verified.

Spider is a DIY stereo network audio receiver built with a Waveshare ESP32-S3 board and a PCM5102A DAC. It integrates with Home Assistant and Music Assistant and supplies line-level audio to powered speakers.

**Hardware:** Waveshare ESP32-S3-DEV-KIT-N16R8-M (16 MB flash, 8 MB octal PSRAM), PCM5102A breakout, USB-C 5 V supply and powered speakers or an amplifier. The included configuration uses ESP-IDF, stereo 48 kHz / 16-bit audio and FLAC media and announcement pipelines.

## Wiring

![Wiring diagram](images/wiring.svg)

| ESP32-S3 | PCM5102A breakout | Purpose |
| --- | --- | --- |
| GPIO12 | BCK / BCLK | I²S bit clock |
| GPIO11 | LCK / LRCK / WS | I²S word clock |
| GPIO8 | DIN | I²S audio data |
| 5V / VBUS | VIN | Breakout power |
| GND | GND, FLT, DEMP | Common ground; FLT and DEMP wired externally to ground in the author's build |

Connect the DAC's line output to **powered speakers or an amplifier** using a stereo 3.5 mm TRS cable. Do not connect passive speakers directly to the DAC. MCLK is not connected in the author's build. PCM5102A breakouts vary: verify the board's voltage requirements and FMT/XSMT settings against its documentation. The author's solder bridges and FMT/XSMT state were not established; the diagram does not specify them. Do not apply 5 V to a GPIO or 3V3 pin.

## Enclosure and printing

The [enclosure](enclosure/) directory contains separate top and bottom STL files, and a Blender generator script. The design targets the board and DAC above. The documented outer dimensions are approximately 72 × 72 × 30 mm. The lid is a tight friction fit; printer tolerances vary, so inspect the slicer preview and verify the fit before final assembly. The v2.3 design has been checked dimensionally but has not been printed or physically accepted. The generator was edited for publication and has not been run or validated in Blender.

The generator targets Blender 5.2. Run `blender --background --python enclosure/generate_spider_case_v2.py` from the repository root; outputs go to `enclosure/generated/`. This command has not been tested here.

## Installation: manual

1. Wire the board and DAC as shown above, checking your particular breakout before applying power.
2. Install ESPHome Device Builder 2026.4.0 or newer in Home Assistant. Open it and create or import a configuration for your ESP32-S3.
3. Create a device in ESPHome Device Builder and paste the contents of [firmware/spider.yaml](firmware/spider.yaml) into its YAML editor, or copy that file into the ESPHome configuration directory. Choose a unique `esphome.name` if necessary. The sample uses `spider-audio`; change it if another device already uses that name.
4. In ESPHome's `secrets.yaml`, define `wifi_ssid` and `wifi_password` for your own network. Do not share their values. Review the configuration and add authentication appropriate for your setup; the supplied source does not configure an API encryption key or OTA password.
5. Validate the configuration in ESPHome and compile it. For the first installation, use ESPHome's installation flow with a suitable USB data cable. For this Waveshare board, its single USB-C connection can expose both the CH343 UART and ESP32 native USB serial ports; select the available serial interface and follow the [manufacturer’s FAQ](https://docs.waveshare.com/ESP32-S3-DEV-KIT-N8R8/FAQ) if needed.
6. Add the discovered ESPHome device in Home Assistant, then add its media player to Music Assistant. Connect powered speakers, start playback at a low volume and test stereo sound. The sample sets the initial player volume to 100%; lower it before use if appropriate.

The sample does not create a fallback access point; if Wi-Fi fails, connect by USB and check ESPHome serial logs. If the device is not discovered, check network connectivity and ESPHome logs. For silence, verify the I²S wiring, DAC board settings, power and the selected Music Assistant player. Compilation confirms neither wiring nor sound quality. These files are tailored to the author's setup; validate your adapted version before flashing.

## AI-assisted setup

> I am using the Spider ESPHome configuration from this repository. Help me adapt it to my Home Assistant and hardware. Ask which ESP32-S3 board, PCM5102A breakout, speakers and Music Assistant setup I have, and whether Wi-Fi secrets are already configured. Do not ask me to reveal their values. Check the board's wiring and voltage requirements without guessing unknown DAC jumpers. If you have Home Assistant MCP access, inspect the relevant entities; otherwise ask me. Identify dependencies, provide an adapted YAML, explain how to validate and flash it, and state what you could not verify. Do not expose my credentials.

Home Assistant MCP can help an AI agent inspect entities, but it is optional.

## Status and scope

The author reported successful playback in their installation and confirmed the 2026-11-19 firmware update. The published YAML has been adapted for release and has not been physically retested as a separate public build. This project does not include the author's Home Assistant automations or voice assistant scripts. The supplied firmware uses an unauthenticated native API and OTA unless you configure protection yourself.

## Licenses

See [LICENSE](LICENSE). External hardware and software remain subject to their respective licenses.

---

## Polska instrukcja

Spider to sieciowy odbiornik dźwięku stereo na ESP32-S3 i przetworniku PCM5102A, współpracujący z Home Assistant i Music Assistant. Plik [firmware/spider.yaml](firmware/spider.yaml) pochodzi z działającej instalacji autora i wymaga dopasowania do Twojej sieci oraz sprzętu.

### Połączenia i obudowa

Połącz GPIO12 z BCK, GPIO11 z LCK, GPIO8 z DIN, 5V/VBUS z VIN oraz masy obu płytek. W egzemplarzu autora FLT i DEMP są dodatkowo połączone z masą. Wyjście DAC podłącz przewodem jack TRS 3,5 mm do głośników aktywnych albo wzmacniacza. Szczegóły i zastrzeżenia są w tabeli i na schemacie powyżej. Płytki PCM5102A mogą się różnić: sprawdź ich dokumentację, nie zgaduj ustawień mostków FMT/XSMT. Nie podawaj 5 V na GPIO ani 3V3.

Pliki STL pokrywy i dna oraz generator dla Blendera znajdują się w [enclosure](enclosure/). Obudowa ma około 72 × 72 × 30 mm i pokrywę na wcisk. Projekt v2.3 sprawdzono wymiarowo, ale nie został wydrukowany ani odebrany fizycznie. Generator zmieniono na potrzeby publikacji, ale nie został uruchomiony ani sprawdzony w Blenderze. Dla Blendera 5.2 polecenie uruchamiane z katalogu repozytorium to `blender --background --python enclosure/generate_spider_case_v2.py`; wyniki trafią do `enclosure/generated/`. Sprawdź podgląd w slicerze i pasowanie na własnej drukarce.

### Instalacja ręczna

1. Połącz płytki według schematu i sprawdź zasilanie swojego modułu DAC.
2. Zainstaluj ESPHome Device Builder w wersji 2026.4.0 lub nowszej. Utwórz urządzenie i wklej zawartość pliku YAML do edytora albo skopiuj go do katalogu konfiguracji ESPHome.
3. Ustaw unikalną nazwę urządzenia. W swoim `secrets.yaml` wpisz `wifi_ssid` i `wifi_password`. Nie publikuj tych danych. Dodaj odpowiednie zabezpieczenie API i OTA, ponieważ przykład ich nie zawiera.
4. Sprawdź konfigurację w ESPHome, skompiluj ją i wgraj przez USB zgodnie z instrukcjami płytki. Ta płytka Waveshare przez jedno USB-C może udostępnić port CH343 i natywny port ESP32; wybierz dostępny port szeregowy. Szczegóły są w [FAQ producenta](https://docs.waveshare.com/ESP32-S3-DEV-KIT-N8R8/FAQ).
5. Dodaj urządzenie ESPHome w Home Assistant, następnie jego odtwarzacz w Music Assistant. Podłącz głośniki aktywne i sprawdź dźwięk stereo. Przed odtwarzaniem zmniejsz głośność: przykład ustawia początkowo 100%.
6. Przykład nie tworzy awaryjnego punktu Wi-Fi. Jeśli połączenie nie działa, sprawdź logi szeregowe przez USB. Jeśli urządzenie lub dźwięk nie działa, sprawdź logi ESPHome, sieć, połączenia I²S, zasilanie i konfigurację swojego DAC. Sama kompilacja nie potwierdza poprawności połączeń ani dźwięku.

### Pomoc agenta AI

> Korzystam z konfiguracji ESPHome Spider z tego repozytorium. Pomóż mi dopasować ją do mojego Home Assistanta i sprzętu. Zapytaj o model ESP32-S3, płytkę PCM5102A, głośniki i Music Assistant oraz o to, czy sekrety Wi-Fi są już skonfigurowane. Nie pytaj o wartości haseł. Pomóż sprawdzić połączenia oraz napięcia, a nieznanych ustawień DAC nie zgaduj. Jeżeli masz dostęp do mojego HA przez MCP, sprawdź potrzebne encje, a jeśli nie, zapytaj mnie. Wskaż zależności, przygotuj dopasowany YAML, opisz walidację i wgranie oraz powiedz, czego nie udało się sprawdzić. Nie ujawniaj moich danych dostępowych.

Połączenie agenta z Home Assistantem przez HA-MCP jest opcjonalne. Autor potwierdził działanie odtwarzacza i aktualizację firmware 19 listopada 2026 r.; publiczna wersja pliku nie była osobno testowana na urządzeniu. Konfiguracja nie zawiera domowych automatyzacji ani skryptów asystenta autora.

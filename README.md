# AI Engineering Stuffs

Moja radionica za praktične vježbe iz AI engineeringa uz kurs Eda Donnera. Svaki projekat ima svoj folder. Svi koriste isti Python, biblioteke i konfiguraciju modela.

| Projekat | Šta vježbam | Kako ga pokrećem |
| --- | --- | --- |
| [01 · Razgovor tri modela](01_model_conversation/conversation.ipynb) | System prompt, zajednička historija i redoslijed poziva | Jupyter ili VS Code |
| [02 · AI radionica](02_gradio/app.py) | Gradio, izbor modela, streaming i generisanje brošure | Python iz terminala |

## Brzi početak

Sve komande pokrećem iz korijena ovog repozitorija, gdje je `pyproject.toml`. Primjeri su za macOS i zsh. Nakon prve instalacije dovoljne su sljedeće komande.

```bash
cd ~/StudioProjects/ai-engineering/ai-engineering-stuffs
uv sync --locked
uv run jupyter lab 01_model_conversation/conversation.ipynb
```

Za drugi projekat otvori novi terminal u istom folderu.

```bash
uv run python 02_gradio/app.py
```

Oba primjera počinju lokalno. Prije prvog upita pokreni Ollamu i preuzmi modele iz vodiča ispod ili odaberi cloud modele i upiši ključeve.

## 1. Prva instalacija

Potrebni su Git, uv, Python 3.12 i browser. Za rad u editoru možeš koristiti VS Code ili Cursor s ekstenzijama Python i Jupyter. Za lokalni rad instaliraj i Ollamu.

Ako koristiš Homebrew, uv možeš instalirati ovako.

```bash
brew install uv
uv --version
git --version
```

Ako nemaš Homebrew, prati [upute za instalaciju uv-a](https://docs.astral.sh/uv/getting-started/installation/). Ako već imaš klon, preskoči kloniranje.

```bash
git clone https://github.com/farismak/ai-engineering-stuffs.git
cd ai-engineering-stuffs
uv python install 3.12
uv sync --locked
uv run python --version
uv run jupyter lab --version
```

- `.python-version` bira Python 3.12. `uv` može instalirati Python za projekat bez mijenjanja sistemskog Pythona.
- `pyproject.toml` navodi direktne zavisnosti. `uv.lock` bilježi i verzije biblioteka od kojih one zavise. Oba fajla idu u Git.
- `uv sync --locked` priprema izolovanu `.venv` prema postojećem lock fajlu. `uv run` koristi tu okolinu bez ručne aktivacije.
- Za novu biblioteku koristi npr. `uv add pandas` tek kad ti zatreba. Za pregled zavisnosti pokreni `uv tree`.

| Biblioteka | Uloga |
| --- | --- |
| openai | Jedan Python klijent za kompatibilne Chat Completions API-je |
| python-dotenv | Čitanje lokalnog .env fajla |
| jupyterlab, ipykernel | Interfejs za notebook i Python proces koji izvršava ćelije |
| gradio | Lokalna web aplikacija i postepeno prikazivanje odgovora |
| requests, beautifulsoup4 | Preuzimanje HTML-a i izdvajanje teksta pomoću bs4 |

## 2. Konfiguracija i API ključevi

Nakon svježeg kloniranja napravi lokalni fajl iz predloška. Opcija `-n` čuva postojeći fajl.

```bash
cp -n .env.example .env
git check-ignore .env
```

Otvori `.env` u editoru. Imena ključeva odgovaraju primjerima iz kursa. Vrijednosti upisuj samo u lokalni fajl.

```dotenv
OPENAI_API_KEY=
ANTHROPIC_API_KEY=
GOOGLE_API_KEY=
```

| Model | Gdje napraviti ključ | Varijabla za naziv modela |
| --- | --- | --- |
| GPT | [OpenAI](https://platform.openai.com/api-keys) | OPENAI_MODEL |
| Claude | [Anthropic](https://console.anthropic.com/) | ANTHROPIC_MODEL |
| Gemini | [Google AI Studio](https://aistudio.google.com/apikey) | GOOGLE_MODEL |
| Ollama | Lokalno, bez cloud ključa | OLLAMA_MODEL |

Zadrži i redove s nazivima modela iz predloška. Početni nazivi dolaze iz vježbi. Ako tvoj račun nema pristup nekom modelu, zamijeni njegov naziv dostupnim modelom koji podržava Chat Completions. Nakon izmjena ponovo pokreni ćelije ili aplikaciju.

Svaki projekat učitava isti `.env` pomoću `load_dotenv(override=True)`. U notebooku možeš pratiti izbor klijenta za svakog učesnika, a u aplikaciji ga biraš iz menija. Za lokalni model koristi se adresa `http://127.0.0.1:11434/v1` i lokalna oznaka `ollama` umjesto pravog ključa.

**Privatnost i troškovi.** Cloud model prima poslani prompt, uključujući historiju ili tekst stranice. Pozivi mogu trošiti API kredite. Ne dodaj ključeve u kod, predložak, rezultate ćelija ili Git. Prije objave notebooka pregledaj izlaze i po potrebi izaberi Clear All Outputs.

## 3. Lokalni modeli preko Ollame

Instaliraj [Ollamu](https://ollama.com/download), pokreni aplikaciju i provjeri server.

```bash
ollama list
```

Ako server ne radi, pokreni `ollama serve` u zasebnom terminalu i ostavi ga otvorenog. Ako aplikacija već radi, dovoljan je postojeći server.

```bash
ollama pull phi3
ollama pull llama3.2:1b
ollama pull gemma3:270m
ollama list
ollama run phi3 "Explain Python in one sentence."
```

Za Gradio je dovoljan jedan odabrani model. Za lokalni razgovor preuzmi sva tri. Modeli su zajednički za projekte na računaru, pa ih ne moraš ponovo preuzimati ako ih vidiš u `ollama list`. Prvi odgovor može kasniti dok se model učitava u memoriju. Manji modeli mogu slabije pratiti uloge ili pisati na bosanskom.

## 4. Projekat 01 · Razgovor tri modela

U JupyterLabu otvori notebook preko komande iz brzog početka. U VS Codeu otvori folder repozitorija, zatim notebook i **Select Kernel → Python Environments → .venv/bin/python**. Pokreni ćelije redom sa Shift+Enter ili koristi Run All.

U drugoj Python ćeliji podesi `mode`, `rounds` i `topic`.

| mode | Maya | Noah | Priya | Potrebni ključevi |
| --- | --- | --- | --- | --- |
| local | Phi3 | Llama 3.2 1B | Gemma 3 270M | Nijedan |
| mixed | GPT | Claude | Phi3 | OpenAI, Anthropic |
| cloud | GPT | Claude | Gemini | OpenAI, Anthropic, Google |

Za primjer s kursa postavi `mode = "cloud"` i `rounds = 3`. To je devet API poziva. Ako imaš samo OpenAI i Anthropic ključeve, izaberi `mixed`. Početni `local` pokreće jednu rundu bez cloud poziva.

Maya preispituje tvrdnje, Noah traži kompromis, a Priya provjerava argumente. Svaki poziv dobija dvije poruke. System opisuje ulogu, a user sadrži historiju spojenu pomoću `join()`. Nakon odgovora `append()` odmah dopunjava listu. Zato Priya već u prvoj rundi vidi oba prethodna odgovora.

**Vježba.** Nakon jedne runde provjeri `len(conversation)`. Očekivani rezultat je 4 zbog moderatora i tri sagovornika. Ponovno pokretanje posljednje ćelije započinje novi razgovor. Nakon restarta kernela pokreni sve ćelije ispočetka.

## 5. Projekat 02 · Gradio i streaming

Pokreni `uv run python 02_gradio/app.py` i otvori adresu iz terminala, obično [localhost:7860](http://127.0.0.1:7860). Aplikacija sluša samo na lokalnom računaru. Za zaustavljanje koristi Ctrl+C.

1. Odaberi **Pitanje**, unesi „Objasni Python yield u dvije rečenice“, odaberi model i klikni **Pošalji**.
2. Prebaci na **Brošura**, unesi naziv kompanije i puni URL javne početne stranice. Izaberi model i pošalji upit.
3. Ponovi isti upit drugim modelom i uporedi brzinu i kvalitet odgovora.

Svaki upit je zaseban. Svaka kartica ima svoj `gr.Interface`. Gradio šalje vrijednosti iz liste `inputs` funkciji `fn` istim redom. Kartica Pitanje poziva `stream_model`, a Brošura poziva `stream_brochure`, koja pripremi tekst stranice i pomoću `yield from` proslijedi odgovor iz `stream_model`. Uz `stream=True` stižu dijelovi teksta. Petlja ih spaja u `result`, a `yield result` osvježava isti prikaz odgovora.

Za brošuru funkcija `fetch_website_contents` iz [scraper.py](02_gradio/scraper.py) vraća naslov i tekst početne stranice, ukupno do 2.000 znakova. Funkcija `fetch_website_links` izdvaja linkove za dodatne vježbe. Brošura ih ne prati. Stranice koje traže prijavu, blokiraju automatizovane zahtjeve ili učitavaju tekst JavaScriptom mogu dati slab rezultat. Koristi poznate javne URL-ove. Aplikacija je za lokalnu vježbu i nema zaštitu za javni servis koji preuzima proizvoljne URL-ove.

## 6. Ako nešto zapne

| Simptom | Šta provjeriti |
| --- | --- |
| ModuleNotFoundError | Pokreni `uv sync --locked` iz korijena i izaberi kernel ovog repozitorija. |
| NameError u notebooku | Pokreni ranije ćelije koje definišu funkcije i varijable. |
| Ollama ne odgovara | Provjeri `ollama list`, server i tačan naziv modela s oznakom verzije. |
| 401 ili 403 | Provjeri ključ i dozvole odabranog providera. |
| 404 | Provjeri naziv cloud modela ili preuzmi lokalni model. |
| 429 | Provjeri limit zahtjeva, raspoložive kredite i kvotu. |
| Port je zauzet | Provjeri adresu koju ispiše Gradio ili zaustavi prethodni proces. |

## 7. Dodavanje sljedeće vježbe

Otvori novi folder, npr. `03_chatbot/`, i dodaj `app.py` ili notebook. Učitaj `.env` kao u prvoj ćeliji projekta 01, dodaj potrebne biblioteke pomoću `uv add` i dopuni tabelu projekata na vrhu. Svaka vježba ostaje u svom folderu, a konfiguracija i okruženje ostaju zajednički.

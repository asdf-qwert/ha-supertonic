# Supertonic 3 pro Home Assistant

[English](README.md) · [Ověření](TESTING.md) · [Podmínky modelu](THIRD_PARTY.md)

Lokální hlasové odpovědi pro Assist. V každém z 31 jazyků si můžeš zvolit hlas F1 až F5 nebo M1 až M5. Převod čísel mění pouze českou výslovnost. Na obrazovce zůstane například „2 kWh“, v reproduktoru uslyšíš „dvě kilowatthodiny“.

## Instalace

[Přidat repozitář do Home Assistantu](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fasdf-qwert%2Fha-supertonic)

1. Přečti si [licenci modelu včetně omezení v příloze A](https://huggingface.co/Supertone/supertonic-3/blob/3cadd1ee6394adea1bd021217a0e650ede09a323/LICENSE). MIT se vztahuje pouze na vlastní kód aplikace.
2. V Home Assistant OS otevři **Nastavení → Aplikace → Obchod s aplikacemi → ⋮ → Repozitáře**. Přidej `https://github.com/asdf-qwert/ha-supertonic`.
3. Nainstaluj a spusť **Supertonic 3**. Sestavení potřebuje internet pro stažení knihoven, modelu a hlasů. Samotná syntéza pak funguje bez internetu.
4. V **Nastavení → Zařízení a služby** potvrď nalezenou službu **Wyoming Protocol**. Pokud už pro ni položku máš, nepřidávej druhou. Pro ruční připojení použij název hostitele z informací o aplikaci a interní port 10209. Zveřejnění portu ponech vypnuté. Wyoming nemá přihlášení.
5. V **Nastavení → Hlasoví asistenti** otevři asistenta a v převodu textu na řeč vyber **Supertonic 3 → čeština → F1**. Ulož a vyzkoušej náhled. Rozpoznávání řeči můžeš nechat beze změny.

## Nastavení aplikace

| Volba | Výchozí | Účel |
| --- | --- | --- |
| Jazyk | cs | Záložní nastavení pro klienty bez určení jazyka |
| Hlas | F1 | Použije se, když klient neurčí hlas |
| Kroky syntézy | 6 | 2 až 10, více kroků prodlouží výpočet |
| Rychlost | 1 | 0,7 až 1,4, vyšší číslo znamená rychlejší řeč |
| Vlákna | 2 | 1 až 4, na sdíleném serveru začni s jedním nebo dvěma |
| Česká čísla a jednotky | zapnuto | Teplota, procenta, elektrické veličiny, délka a tlak |

Po změně voleb restartuj aplikaci. Hlas zvolený v Assist má přednost. U přímého volání Wyoming použij například `cs-F1` nebo `sk-M3`.

Převod používá jednoduchá pravidla. Nepokrývá všechny pády, zkratky ani data. Jedna žádost přijímá nejvýše 4 000 znaků. Zvuk se začne odesílat po dokončení syntézy.

Aplikace má vlastní identifikátor. Pokud přecházíš z místního prototypu, ponech ho funkční, dokud novou službu neověříš. Návrat provedeš výběrem původního hlasového výstupu v Assist.

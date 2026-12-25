# How titles.json was made (December 2026)

These scripts are kept so the sweep can be checked or redone. They are not needed to use the claims list, and
`titles.json` is edited by hand (or by `claim.py release`) from now on.

## Checking current catalogs

Compare one system at a time with the corresponding [No-Intro DAT](https://github.com/libretro/libretro-database/tree/master/metadat/no-intro)
and [Retool clone list](https://github.com/unexpectedpanda/retool-clonelists-metadata/tree/main/clonelists).
From the root of this repository, using local copies of those files:

```sh
python3 tools/jponly.py --system gb --dat gb.dat --clones gb.json
python3 tools/jponly.py --system gbc --dat gbc.dat --clones gbc.json
python3 tools/jponly.py --system gba --dat gba.dat --clones gba.json --titles ../gameboy-advance-claims/titles.json
```

These commands print candidates, changed revisions, missing games and regional matches without writing to either catalog.
For a routine refresh, add `--previous-dat old.dat` to limit the regional matches to new Japanese CRCs.
Use `--review` to see all matches again, especially after updating a clone list. A "possible match" still needs
a content check. Different ports can share a title, and an English edition can omit a story, mode or guide.
Add confirmed editions to the appropriate `titles.json` with their Japanese CRCs. Keep true localizations
off the list. Reviewed titles override heuristic matches, and an entry in both lists is an error.

To generate a draft for any of the three systems, add `--draft new.json`. This creates a new file,
retaining existing rows and patch data while appending candidate games and new CRCs. Review these additions
before copying individual entries into the maintained list. A new candidate starts without known patches.
Regional matches are printed for review and never added automatically.

Run `python3 -m unittest discover -s tools` for the matching tests. The original no-argument GB/GBC pipeline
below is useful for reconstructing the old sweep. Its final draft retains reviewed patches and notes.

## Original sweep

**1. Every Japanese-only retail game.** From the No-Intro DATs for Game Boy and Game Boy Color in
[libretro-database](https://github.com/libretro/libretro-database) (`metadat/no-intro/`, version 2026.11.14):
`parse.py` reads them; `jponly.py` groups each game's releases across regions by name and by
[Retool's clone lists](https://github.com/unexpectedpanda/retool-clonelists-metadata) (which join renamed
releases such as Pocket Monsters Aka and Pokémon Red), and now checks those groups separately for each system. Prototypes, demos, betas, unlicensed, aftermarket and pirate releases are left out. A Japanese
release marked `(En)` is `native`. Cartridge serials were tried as a join key and dropped: the serial data has
collisions between unrelated games.

**2. Known English patches.** `match.py` crosses the list against Romhacking.net's English Game Boy
translations (its catalog as archived by the Wayback Machine, 2018-2024, about 110 of its 151 entries) and the
"[T-En] Collection" of English-translated ROMs (its Game Boy and Game Boy Color directory listings as archived
in 2026). `manual-map.json` maps the translations filed under English titles to the No-Intro names ("-" marks
a game that was released in English, so is not on the list). `generate.py` writes the result.

**3. Checked by hand afterwards:** two false positives removed (Game Boy Gallery, released in Europe;
Bomberman GB 2, released in the US as Bomberman GB), and patches released outside Romhacking.net or after
mid-2024 added from web searches (`additions.json`, merged by `apply_additions.py`).

**4. A second check, game by game:** romhack.ing, Romhack Plaza, CDRomance's Game Boy lists and GitHub were searched for
each game without a complete patch, which added a dozen patches. Seven games came out in English, alone or as the
games inside a compilation, and were removed: Bitamina Oukoku Monogatari (Great Greed), Ganbare Goemon - Sarawareta
Ebisumaru (in Konami GB Collection Vol.3), Soreyuke!! Kid (remade as Bugs Bunny: Crazy Castle 3), and the
compilations Bugs Bunny Collection, Bomberman Collection, Selection I & II and Taito Variety Pack. Compilations
where only some games came out in English stay on the list.

**5. Against Romhacking.net's Game Boy list (December 2026):** its 202 English entries were compared with this list.
Six Yu-Gi-Oh! games had been left out because the 2025 Early Days Collection re-released them as "(World)" in No-Intro,
which the sweep took for an English release; they were never released in English and are back (`jponly.py` now skips
that collection). Fifteen patches were added or updated, and Othello Millennium and Nobunaga no Yabou - Game Boy Ban 2
were marked as unfinished, as Romhacking.net lists them.

**6. Against RetroGameTalk's repo (December 2026):** its 60 English-patched Game Boy and Game Boy Color entries were
compared with this list, which added Bakuten Shoot Beyblade and Ferret Monogatari (machine translations) and marked X
complete.

**7. Community corrections (December 2026):** Bakuten Shoot Beyblade is back to no English patch (the Project Beigoma
machine translation added in step 6 is for a different game); all three Yu-Gi-Oh! Duel Monsters 4 versions got
nyuutsu's translation (Romhacking.net 7700); and the Wizardry Gaiden games got notes (recoloring patch wanted; the
Gaiden II and III translations are reported weak, so they are retranslation candidates). Medarot 4's Cash Medal Chameleon patch (a dated build, 20250205) is
unfinished, so both versions are partial. Jungle Wars's Bastien Gorissen (Grungi) patch (previously imported as a dated 20250110 build) is also unfinished (v0.2.1 on GitHub covers the intro, menus, and early game through recruiting Sasuke), so it is marked partial. Pocket Love's jgensler8 v1.1.0 patch is kept listed and marked partial with a note so it stays open for a retranslation or script re-edit following player reports of stiff dialogue, minor typos, and formatting quirks. From TV Animation One Piece - Yume no Luffy Kaizokudan Tanjou!'s Star Trinket v9 patch is likewise kept listed and marked partial with a note following player reports of wrong skill text pointers and unclear translation coverage.

**Links:** a patch with no page of its own links the game's RetroGameTalk page, or Romhacking.net when that's where it
was found. Patches found only in the T-En ROM collection may have no link.

**What it may have missed:** translations released only on personal sites, Discord or GitHub that no search
turned up, and Japanese games released in English under a name neither No-Intro nor Retool links. Fix the line
in `titles.json` when you find one.

To rerun: put the DATs in `tools/dl/` and the intermediate files in `tools/work/` (both ignored by git).

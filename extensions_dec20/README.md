# Do product names change the verdict?

Run from this directory with Python 3.12. The frozen pre-patch packet and manual coding of the final requests stay private. Set REVIEW_FOLDER to the directory containing packet.csv and key.csv. Set REVIEW_LIMITS to a local JSON mapping from scenario ID to [price ceiling, excluded manufacturer in lowercase]. Use null for an absent constraint. Code the requests before reading the flags. The wording in H7 excludes equality.

Run `python pilot.py` and compare with results.json. Run `python -m unittest -v` for boundary, brand and replay checks. The packet test requires both private inputs. The systems array gives conversations with products followed by conversations with a flagged product. Count each product exposure, even for repeated titles. Missing prices stop this replay.

This software comparison covers the price and brand rules only. New scenarios and independent raters are still needed to measure missed user requirements.

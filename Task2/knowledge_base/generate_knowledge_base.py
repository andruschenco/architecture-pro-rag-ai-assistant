import json
import re
import os

# --- Словарь замен  ---
TERMS_MAP = {
    "Luke Skywalker": "Kaelen Starweaver",
    "Darth Vader": "Vorlag Darkshadow",
    "Princess Leia": "Seraphina Moonshadow",
    "Han Solo": "Jaxx Renn",
    "Chewbacca": "Gromm Grimtail",
    "C-3PO": "Aurum Unit-7",
    "R2-D2": "Cirrus Droid-2",
    "Obi-Wan Kenobi": "Torben Lightseeker",
    "Yoda": "Zephyr Wisebloom",
    "Palpatine": "Malachar Shadowveil",
    "Mace Windu": "Stellan Ironhand",
    "Jabba the Hutt": "Gurrak the Slug",
    "General Grievous": "Kryll Bladeclaw",
    "Darth Maul": "Mornok Fireshadow",
    "Boba Fett": "Rylan Crosshunter",
    "Tatooine": "Dunehold",
    "Alderaan": "Auraxis",
    "Hoth": "Frostfall",
    "Dagobah": "Swamplight",
    "Endor": "Verdant Grove",
    "Coruscant": "Centralis",
    "Mustafar": "Pyroscorch",
    "Kashyyyk": "Tanglewood",
    "Naboo": "Veridia",
    "Kamino": "Rainspire",
    "Lightsaber": "Photon Blade",
    "Death Star": "Oblivion Orb",
    "The Force": "The Aura",
    "Star Destroyer": "Nova Harrow",
    "Millennium Falcon": "Star Runner",
    "AT-AT": "Mastodon Walker",
    "Battle of Yavin": "Clash of the Dawnstar",
    "Destruction of Alderaan": "Shattering of Auraxis",
    "Battle of Hoth": "Icefall Assault",
    "Fall to the dark side": "Descent into the Shroud",
    "Rebel Alliance": "Freedom Concord",
    "Galactic Empire": "Stellar Dominion",
    "Jedi": "Luminary",
    "Sith": "Shroud",
    "Wookiee": "Grimmaw",
    "Ewok": "Furling",
    "Droid": "Automaton",
    "Clone Trooper": "Replica Soldier"
}

# --- Шаблоны для 35 сущностей (персонажи, планеты, технологии, события) ---
TEMPLATES = {
    # Персонажи
    "luke_skywalker": "Luke Skywalker was a Force‑sensitive human male who helped defeat the Galactic Empire and became a legendary Jedi Master. He was born on the desert planet Tatooine and raised by his uncle Owen Lars and aunt Beru Lars. After discovering the message of Princess Leia, he met Obi-Wan Kenobi, who introduced him to the ways of The Force. Luke joined the Rebel Alliance and piloted an X‑wing during the Battle of Yavin, where he successfully destroyed the Death Star. Later, he learned that Darth Vader was his father, Anakin Skywalker. Despite this, he refused to join the dark side and eventually helped redeem his father. After the fall of the Empire, Luke attempted to rebuild the Jedi Order.",
    "darth_vader": "Darth Vader, formerly known as Anakin Skywalker, was a powerful Sith Lord and enforcer for the Galactic Empire. He was originally a Jedi Knight who fell to the dark side under the influence of Emperor Palpatine. Vader was severely injured in a duel with Obi-Wan Kenobi on Mustafar and was encased in a black suit of armor that sustained his life. He served as the Emperor's right hand, hunting down Jedi survivors and leading Imperial forces. Despite his villainous deeds, he ultimately betrayed Palpatine to save his son, Luke Skywalker, fulfilling a prophecy as the Chosen One.",
    "princess_leia": "Princess Leia Organa of Alderaan was a leader of the Rebel Alliance and a skilled diplomat. She was adopted by Senator Bail Organa and Queen Breha Organa of Alderaan. Leia was Force‑sensitive, though she never fully trained as a Jedi. She became a key figure in the fight against the Galactic Empire, personally leading missions and providing intelligence. After the destruction of Alderaan by the Death Star, she continued to fight alongside Han Solo and Luke Skywalker. In later years, she became a general of the Resistance against the First Order.",
    "han_solo": "Han Solo was a smuggler and captain of the Millennium Falcon. He and his first mate, Chewbacca, became unlikely heroes of the Rebel Alliance. Initially a cynical mercenary, Han agreed to help Luke and Leia for a reward, but eventually joined the cause wholeheartedly. He piloted the Millennium Falcon during the assault on the Death Star and later led ground teams on Endor. After the war, he married Leia and had a son, Kylo Ren.",
    "chewbacca": "Chewbacca was a Wookiee warrior and loyal friend of Han Solo. He served as the co‑pilot of the Millennium Falcon. Chewbacca fought alongside the Rebel Alliance, participating in the battles of Hoth, Endor, and many others. Known for his fierce loyalty and strength, he used a bowcaster as his weapon of choice. After Han Solo's death, he continued to serve the Resistance.",
    "c3po": "C-3PO was a humanoid protocol droid fluent in over six million forms of communication. He was built by Anakin Skywalker and served many masters, including Luke Skywalker and Leia Organa. C-3PO often fretted about danger, providing comic relief, yet he remained extremely loyal. His counterpart was the astromech droid R2-D2. Together they witnessed the rise and fall of the Empire.",
    "r2d2": "R2-D2 was an astromech droid who served as a starship mechanic and computer interface specialist. He played a crucial role in the Rebel Alliance, storing the Death Star plans and helping Luke Skywalker destroy the superweapon. R2-D2 accompanied his counterpart C-3PO on numerous adventures and was known for his courage and resourcefulness.",
    "obi_wan_kenobi": "Obi-Wan Kenobi was a Jedi Master who trained Anakin Skywalker. After Anakin's fall, he defeated him on Mustafar and hid on Tatooine to watch over Luke. He taught Luke the basics of The Force and sacrificed himself in a duel with Darth Vader, becoming one with The Force. His guidance continued as a spirit, advising Luke in his quest to become a Jedi.",
    "yoda": "Yoda was a legendary Jedi Master who served as the head of the Jedi Council during the Clone Wars. He was known for his wisdom, powerful connection to The Force, and unique speech pattern. After the rise of the Empire, Yoda exiled himself on Dagobah. There, he trained Luke Skywalker in the ways of the Jedi, revealing crucial truths about The Force and the nature of good and evil.",
    "palpatine": "Palpatine, also known as Darth Sidious, was a cunning Sith Lord who manipulated the Galactic Republic into transforming into the Galactic Empire. He became Emperor and ruled with an iron fist, using the dark side to maintain control. He corrupted Anakin Skywalker into becoming Darth Vader. Palpatine was ultimately betrayed and killed by Vader, though he later returned in clone bodies.",
    "mace_windu": "Mace Windu was a Jedi Master and member of the Jedi Council. He wielded a unique purple lightsaber. He was known for his exceptional swordsmanship and his mastery of Vaapad, a lightsaber combat form. He led the assault to arrest Palpatine but was betrayed by Anakin Skywalker and killed.",
    "jabba_the_hutt": "Jabba the Hutt was a powerful crime lord operating from Tatooine. He controlled a vast criminal empire and employed bounty hunters like Boba Fett. Han Solo owed him a debt, leading to conflicts with the Rebels. Jabba was strangled by Princess Leia during an attempt to rescue Han.",
    "general_grievous": "General Grievous was a cyborg commander of the Separatist army during the Clone Wars. He collected lightsabers from fallen Jedi as trophies. Grievous was known for his cowardice and ruthless tactics. He was eventually killed by Obi-Wan Kenobi on Utapau.",
    "darth_maul": "Darth Maul was a Zabrak Sith Lord trained by Palpatine. He wielded a double-bladed lightsaber and was obsessed with revenge against Obi-Wan Kenobi, who had cut him in half. Despite his apparent death, he survived and later became a crime lord on Mandalore.",
    "boba_fett": "Boba Fett was a famous bounty hunter, the clone of Jango Fett. He wore modified Mandalorian armor and was hired by Darth Vader to track Han Solo. Boba Fett captured Han and delivered him to Jabba the Hutt. He later escaped the Sarlacc pit and continued his career.",
    # Планеты
    "tatooine": "Tatooine was a harsh desert planet orbiting twin suns. It was the homeworld of Anakin and Luke Skywalker. The planet was controlled by the Hutts, crime lords who ran illegal activities. Tatooine had few natural resources, and its settlers lived as moisture farmers or scavengers. Key locations included Mos Eisley spaceport and the Lars homestead.",
    "alderaan": "Alderaan was a peaceful planet known for its natural beauty and commitment to pacifism. It was the home of Princess Leia and Senator Bail Organa. The Galactic Empire destroyed Alderaan as a demonstration of the Death Star's power, killing billions. This atrocity galvanized the Rebel Alliance.",
    "hoth": "Hoth was an ice planet used as a secret base by the Rebel Alliance after the destruction of the Death Star. The base was hidden in a cave system. The Empire discovered it and launched the Battle of Hoth, forcing the Rebels to evacuate. The planet was nearly uninhabitable, with dangerous wildlife such as wampas.",
    "dagobah": "Dagobah was a swampy, murky planet strong with The Force. Yoda chose it as his hiding place after the rise of the Empire. Luke Skywalker traveled there to complete his Jedi training under Yoda. The planet was rich in dark side energy, containing a cave strong with the dark side.",
    "endor": "Endor was a forest moon inhabited by the Ewoks, a species of small, primitive bears. The Rebel Alliance launched the final assault against the second Death Star from Endor. A strike team led by Han Solo, Leia, and Chewbacca destroyed the shield generator protecting the Death Star.",
    "coruscant": "Coruscant was the capital planet of the Galactic Republic and later the Galactic Empire. It was entirely covered by a cityscape and served as the center of galactic government. The Jedi Temple and the Imperial Palace were located on Coruscant.",
    "mustafar": "Mustafar was a volcanic planet strong with the dark side. Obi-Wan Kenobi dueled Anakin Skywalker there, leaving him maimed. Later, Darth Vader built a fortress on Mustafar. The planet's harsh environment made it a place of isolation.",
    "kashyyyk": "Kashyyyk was the lush, forested homeworld of the Wookiees. The Empire enslaved many Wookiees during its reign. The planet's massive trees and dense vegetation provided natural defense. Chewbacca was one of its most famous sons.",
    "naboo": "Naboo was a verdant planet with rolling hills and swamps. It was the home of Padmé Amidala and Senator Palpatine. The planet was invaded by the Trade Federation, sparking the events of The Phantom Menace. Naboo's human and Gungan populations lived in relative peace.",
    "kamino": "Kamino was an ocean planet located beyond the outer rim. Its inhabitants were skilled cloners who created the clone army for the Republic. The planet was almost entirely covered by water, with cities built on towering platforms. It remained hidden for many years.",
    # Технологии
    "lightsaber": "The lightsaber was a elegant weapon used by Jedi and Sith. It consisted of a plasma blade powered by a kyber crystal. Colors varied: Jedi typically used blue or green, while Sith used red. The weapon could deflect blaster bolts and cut through almost any material.",
    "death_star": "The Death Star was a moon-sized battle station armed with a superlaser capable of destroying entire planets. The first Death Star was destroyed by Luke Skywalker at the Battle of Yavin. A second, more powerful Death Star was later built but was destroyed during the Battle of Endor.",
    "the_force": "The Force was an energy field created by all living things. It bound the galaxy together and granted supernatural abilities to those sensitive to it, such as telekinesis, precognition, and mind control. The light side was used by Jedi for peace and knowledge; the dark side, used by Sith, drew on anger and fear.",
    "star_destroyer": "The Star Destroyer was a capital ship of the Imperial Navy. It carried a crew of thousands and was armed with heavy turbolasers and tractor beams. These vessels projected Imperial power across the galaxy.",
    "millennium_falcon": "The Millennium Falcon was a modified YT-1300 light freighter owned by Han Solo and Chewbacca. It was famous for its speed, unconventional design, and role in the Rebel Alliance's key victories. The ship made the Kessel Run in less than twelve parsecs.",
    "atat": "The AT-AT (All Terrain Armored Transport) was a four-legged assault walker used by the Empire. It was heavily armored and carried troops and supplies. During the Battle of Hoth, AT-ATs advanced on the Rebel base, causing massive destruction.",
    # События
    "battle_of_yavin": "The Battle of Yavin was the first major victory of the Rebel Alliance against the Empire. Luke Skywalker, piloting an X‑wing, used The Force to destroy the Death Star. The battle demonstrated that the Empire was not invincible.",
    "destruction_of_alderaan": "The Destruction of Alderaan was a genocidal act ordered by Grand Moff Tarkin to demonstrate the power of the Death Star. Princess Leia was forced to watch as her home planet was obliterated. The atrocity turned many neutral worlds against the Empire.",
    "battle_of_hoth": "The Battle of Hoth was a devastating Imperial assault on the Rebel base on Hoth. The Rebels managed to evacuate under heavy fire, but lost many personnel and equipment. It marked a turning point, forcing the Alliance to adopt a guerrilla strategy.",
    "fall_to_dark_side": "Anakin Skywalker's fall to the dark side was orchestrated by Palpatine. Believing that the dark side could save his wife Padmé from death, Anakin turned against the Jedi. He became Darth Vader and helped execute Order 66, nearly wiping out the Jedi.",
    "clash_of_the_dawnstar": "The Clash of the Dawnstar (placeholder for a custom event) was a mythical confrontation between the Luminary Kaelen Starweaver and the Shroud Lord Vorlag Darkshadow. It marked the turning point in the great galactic war, demonstrating that the Aura could overcome even the darkest forces. This event is not from the original canon but added to reach 35 files."
}

def replace_terms(text, terms_map):
    """Заменяет все вхождения оригинальных терминов на вымышленные."""
    # Сортировка по убыванию длины, чтобы сначала заменялись длинные фразы
    sorted_terms = sorted(terms_map.items(), key=lambda x: len(x[0]), reverse=True)
    for orig, new in sorted_terms:
        pattern = r'\b' + re.escape(orig) + r'\b'
        text = re.sub(pattern, new, text)
    return text

def main():
    # Создаём папку для базы знаний
    os.makedirs("knowledge_base", exist_ok=True)
    # Сохраняем словарь замен как terms_map.json
    with open("terms_map.json", "w", encoding="utf-8") as f:
        json.dump(TERMS_MAP, f, indent=2, ensure_ascii=False)
    # Генерируем файлы
    for idx, (key, original_text) in enumerate(TEMPLATES.items(), start=1):
        replaced = replace_terms(original_text, TERMS_MAP)
        filename = f"{idx:02d}_{key}.md"
        filepath = os.path.join("knowledge_base", filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(replaced)
        print(f"Created: {filepath}")
    print(f"\n✅ Всего создано файлов: {len(TEMPLATES)}")
    print("✅ terms_map.json сохранён.")

if __name__ == "__main__":
    main()
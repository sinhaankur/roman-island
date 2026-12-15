# wars.py: Rome's wars by year, with where the legions march, and what each war meant for ideas at home
import sys; sys.path.insert(0, '/home/claude/roman/assets')
import orbis
orbis.IRP = 20.0; orbis.A_ = 0.0235; orbis.P_ = 0.978
W = [
 (-264, -241, 'BELLVM PVNICVM I', 'The First Punic War', 15.55, 38.19, 'Messana, Sicily', "Rome's first war overseas, fought against Carthage for Sicily. To win it, Rome built its first great war fleet. In the Greek cities of Sicily, Roman soldiers met Greek theatres, temples and teachers."),
 (-218, -201, 'BELLVM PVNICVM II', 'The Second Punic War', 9.27, 36.30, 'Zama, Africa', 'Hannibal crossed the Alps with elephants and beat Rome at Cannae in 216 BCE. Scipio carried the war to Africa and won at Zama in 202 BCE. Rome came out as the strongest power in the western Mediterranean.'),
 (-171, -168, 'BELLVM MACEDONICVM', 'The Third Macedonian War', 22.60, 40.37, 'Pydna, Macedonia', "Rome defeated King Perseus at Pydna in 168 BCE. A thousand Greek hostages were sent to Italy, among them the historian Polybius, who became a friend of the young Scipio. The king's library came to Rome too."),
 (-149, -146, 'BELLVM PVNICVM III', 'The Third Punic War', 10.32, 36.85, 'Carthage', 'Rome besieged and destroyed Carthage in 146 BCE. In the same year Rome sacked Corinth, and Greek art, books and craftsmen flowed to the city.'),
 (-58, -50, 'BELLVM GALLICVM', 'The Gallic Wars', 4.50, 47.54, 'Alesia, Gaul', 'Julius Caesar conquered Gaul in eight years and wrote the story himself. The siege of Alesia in 52 BCE ended the revolt of Vercingetorix. The fame and wealth he won carried him into civil war.'),
 (43, 61, 'BELLVM BRITANNICVM', 'The conquest of Britain', -0.10, 51.51, 'Londinium, Britain', "Emperor Claudius invaded Britain in 43 CE. Boudica's revolt burned Londinium in 60 or 61 CE before it was crushed."),
 (66, 73, 'BELLVM IVDAICVM', 'The Jewish War', 35.23, 31.78, 'Jerusalem', 'Titus captured Jerusalem in 70 CE and destroyed the Temple. The spoils helped pay for the Colosseum, and the Arch of Titus shows them carried through Rome.'),
 (101, 106, 'BELLVM DACICVM', "Trajan's Dacian Wars", 23.31, 45.62, 'Sarmizegetusa, Dacia', "Trajan conquered Dacia, north of the Danube. Trajan's Column in Rome tells the story in a spiral of carved scenes, and Dacian gold helped pay for his Forum."),
 (114, 117, 'BELLVM PARTHICVM', "Trajan's Parthian War", 44.58, 33.09, 'Ctesiphon, Mesopotamia', 'Trajan marched east and took the Parthian capital. The empire reached its greatest size. His successor Hadrian soon gave the new eastern provinces up.'),
 (166, 180, 'BELLVM MARCOMANNICVM', 'The Marcomannic Wars', 16.86, 48.11, 'Carnuntum, on the Danube', 'Marcus Aurelius spent years on the Danube frontier fighting the Marcomanni and Quadi. In camp, at Carnuntum and by the river Granua, he wrote the private notes we call the Meditations.'),
 (250, 271, 'BELLVM GOTHICVM', 'The Gothic invasions', 26.55, 43.52, 'Abritus, Moesia', 'Goths crossed the Danube, and Emperor Decius died fighting them at Abritus in 251 CE. Plague and civil wars came at the same time. In 271 CE Aurelian began new walls around Rome itself.'),
 (376, 382, 'BELLVM GOTHICVM', 'The Battle of Adrianople', 26.56, 41.68, 'Adrianople, Thrace', 'Goths fleeing the Huns crossed into the empire. At Adrianople in 378 CE they destroyed an eastern Roman army and killed Emperor Valens.'),
]
def wars():
    out = []
    for (y0, y1, la, en, lo, lt, where, text) in W:
        x, z = orbis.ll_to_flat(lo, lt); out.append(dict(y0=y0, y1=y1, la=la, en=en, to=[round(x, 3), round(z, 3)], where=where, text=text))
    return out
if __name__ == '__main__':
    import rome
    for w in wars(): print(w['en'], w['to'], round(((w['to'][0] - rome.CX) ** 2 + (w['to'][1] - rome.CZ) ** 2) ** 0.5, 1))

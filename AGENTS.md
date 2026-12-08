# Cheat Sheet für Fundamentals of Artificial Intelligence (TUM)

## Beim Programmieren erklären

- Erkläre Matthias bei jeder Codeänderung kurz auf hoher Ebene, was der Code tut, welche Methode du gewählt hast und warum sie hier passt. Nutze nach Möglichkeit ein konkretes Beispiel aus der Änderung.
- TUM-Live-Transkripte und ihre Zeitstempel dienen vorerst als Kontext für Fragen zur Vorlesung. Übernimm daraus erst auf ausdrücklichen Wunsch Inhalte oder Zeitstempel ins Cheat Sheet.

## Inhalte einarbeiten

- Analysiere neu bereitgestellte Vorlesungsfolien, Übungsblätter und Musterlösungen auf prüfungsrelevante Konzepte. Prüfe vor Änderungen die vorhandenen Kapitel auf Überschneidungen.
- Der Materialstand ist vorläufig. Wenn der Nutzer später weitere Folien, Übungsblätter, Lösungen oder Prüfungshinweise bereitstellt oder auf neue Dateien im Kursordner hinweist, ordne sie der Veranstaltung und dem passenden Thema zu. Ergänze oder präzisiere auch bereits bearbeitete Kapitel anhand der neuen Quellen.
- Ergänze das bestehende Cheat Sheet in der passenden Datei unter `chapters/`. Lege bei Bedarf eine Themendatei an und binde sie in `main.tex` mit `\input` ein. Halte die Kapiteltexte auf Englisch und übernimm die Notation der Lehrveranstaltung.
- Halte die Veranstaltungen getrennt. Fundamentals of Artificial Intelligence liegt im Hauptverzeichnis. Weitere Kurse haben unter `courses/` ein eigenes `main.tex` und eigene Kapitel.
- Erfasse Definitionen, wichtige Sätze, Formeln und Algorithmen mit ihren Voraussetzungen. Halte den Text kompakt und mathematisch präzise. Vermeide Wiederholungen und ändere bestehende Inhalte nur aus fachlichen oder strukturellen Gründen.
- Gestalte die Cheat Sheets auch als Formelsammlung. Setze zentrale Gleichungen in eigene, gut lesbare Blöcke und hebe Schlüsselformeln gezielt hervor. Übernimm die Symbolik der jeweiligen Vorlesung und definiere Variablen und Voraussetzungen bei der Formel. Stelle mehrere Fälle oder Verfahren in einer Tabelle gegenüber, wenn das den Vergleich erleichtert.
- Die Formelsammlung ergänzt die Lerninhalte. Bewahre Definitionen, Schlüsselkonzepte, Voraussetzungen, Algorithmen sowie kurze Erklärungen und Beispiele auch bei Layoutänderungen. Erkläre zentrale Formeln in Worten, wenn das ihre Anwendung verständlicher macht.
- Erkläre wichtige Grundbegriffe bei der ersten Verwendung in einfachen Worten. Nutze bei leicht verwechselbaren Begriffen wie Batch, Trainingsschritt und Epoche ein kurzes Zahlenbeispiel.
- Vermerke die Herkunft direkt beim jeweiligen Eintrag in einem LaTeX-Kommentar. Nenne die Vorlesung oder das Übungsblatt und, soweit verfügbar, Foliennummer, Aufgabe oder Teilaufgabe. Weise auf eine verwendete Musterlösung hin.
- Frage bei Unklarheiten oder Widersprüchen nach und lasse die betreffende Aussage bis zur Klärung offen. Erfinde keine Vorlesungsinhalte oder Quellen.
- Extrahiere aus Übungen allgemeine Konzepte, Voraussetzungen und Methoden. Füge vollständige Musterlösungen nur auf ausdrücklichen Wunsch hinzu.
- Kompiliere nach Änderungen `main.tex`, wenn ein LaTeX-Compiler verfügbar ist. Prüfe das Ergebnis auf Fehler und melde offene Punkte.

## Git und ShareLaTeX

- Prüfe vor Änderungen Arbeitsbaum, Branch und Remotes. Bewahre vorhandene Nutzeränderungen. Lösche Dateien oder vorhandene Inhalte nur mit ausdrücklicher Zustimmung.
- Verwende `github` als zentrale Versionsverwaltung. Behandle `sharelatex` als separaten Remote, dessen Historie und Branches unabhängig sein können.
- Prüfe vor einer ausdrücklich gewünschten Synchronisierung die aktuellen Remote-Stände und ihre gemeinsame Historie. Kläre bei auseinanderlaufender oder unabhängiger Historie den Abgleich mit dem Nutzer, bevor du sie zusammenführst.
- Pushe nur auf ausdrückliche Anweisung und zum vereinbarten Remote. Verwende weder Force-Pushes noch History-Rewrites.

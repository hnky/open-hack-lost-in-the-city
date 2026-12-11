# Data

The [city-guide/](city-guide/) folder contains 20 San Francisco guide chapters
used as the retrieval source for the city-guide specialist.

Open Hack cities have their own 20-chapter guides covering history,
neighborhoods, landmarks, culture and transport:
[Philadelphia](philadelphia-city-guide/01_introduction.md),
[Chicago](chicago-city-guide/01_introduction.md),
[St. Louis](st-louis-city-guide/01_introduction.md),
[Mexico City](mexico-city-city-guide/01_introduction.md) and
[Tel Aviv](tel-aviv-city-guide/01_introduction.md). A folder
named `<game slug>-city-guide` is added to that game's player ZIP alongside the
quest-specific guides from the player's published game version. Each city's
door-note source is `<game slug>-door-note.svg`; its rendered PNG lives in
**player/assets**.

The [city-guide exercise](../player/guided/07_create_the_city_guide_knowledge_base.md)
explains how to turn the uploaded guide content into a Foundry IQ knowledge base.
The local folder name does not change the `city-guide` blob container name.

Game seed quests remain with the server in
[quests.json](../src/services/game-server/quests.json), so its container can
load them without an additional data mount.

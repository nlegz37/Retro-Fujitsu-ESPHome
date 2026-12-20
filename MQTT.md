> **Préfixe des topics** : les exemples ci-dessous utilisent `aircon16`. Le préfixe est le « Nom du module »
> réglé sur la page web (Expert → « Nom du module », puis « Nom du module - Appliquer (redemarre) »).
> Sans nom, c'est le nom technique `aircon-xxxxxx` (fin de l'adresse MAC).

# Intégration MQTT

Le module publie ses entités sur le broker MQTT et annonce lui-même sa
configuration (découverte au format Home Assistant). Home Assistant et le
plugin Jeedom **MQTT Discovery** créent alors l'appareil automatiquement.
L'intégration manuelle dans MQTT Manager reste possible avec les topics
ci-dessous.

## Réglages

- **Broker, port, utilisateur, mot de passe** : valeurs par défaut dans
  `substitutions:` (en tête de `retrofujitsu.yaml`) et `secrets.yaml`,
  modifiables ensuite depuis la page web du module (rubrique « MQTT - … »,
  puis bouton « MQTT - Appliquer »).
- **Préfixe des topics** : `aircon16` (`topic_prefix`).
- **Préfixe de découverte** : `homeassistant`.
- **Disponibilité** : `aircon16/status` = `online` / `offline` (retenu).

Compiler et flasher : `py -3.12 -m esphome run retrofujitsu.yaml`

## Topics principaux

| Rôle | État (lecture) | Commande (écriture) | Valeurs |
| --- | --- | --- | --- |
| Mode (select simple) | `aircon16/select/mode/state` | `aircon16/select/mode/command` | `Off`, `Auto`, `Cool`, `Heat`, `Dry`, `Fan Only` |
| Ventilation (select) | `aircon16/select/fan_speed/state` | `aircon16/select/fan_speed/command` | `Auto`, `Low`, `Medium`, `High` |
| Consigne (number) | `aircon16/number/set_temperature/state` | `aircon16/number/set_temperature/command` | 16 à 30 |
| Mode Éco | `aircon16/switch/economy_mode/state` | `aircon16/switch/economy_mode/command` | `ON` / `OFF` |
| Autorisation de pilotage | `aircon16/switch/aircon_control_enabled/state` | `aircon16/switch/aircon_control_enabled/command` | `ON` / `OFF` |
| Climat : mode | `aircon16/climate/fujitsu_heat_pump/mode/state` | `aircon16/climate/fujitsu_heat_pump/mode/command` | `off`, `cool`, `heat`, `dry`, `fan_only`, `auto` ou `heat_cool` |
| Climat : consigne | `aircon16/climate/fujitsu_heat_pump/target_temperature/state` | `aircon16/climate/fujitsu_heat_pump/target_temperature/command` | ex. `22` |
| Climat : ventilation | `aircon16/climate/fujitsu_heat_pump/fan_mode/state` | `aircon16/climate/fujitsu_heat_pump/fan_mode/command` | `auto`, `low`, `medium`, `high` |
| Température pièce (selon « Température affichée ») | `aircon16/sensor/room_temp/state` | — | °C |
| Température télécommande | `aircon16/sensor/temperature_telecommande/state` | — | °C |
| Sonde SHT40 : température | `aircon16/sensor/sonde_temperature/state` | — | °C |
| Sonde SHT40 : humidité | `aircon16/sensor/sonde_humidite/state` | — | % |
| Température affichée (select) | `aircon16/select/temperature_affichee/state` | `aircon16/select/temperature_affichee/command` | `Telecommande`, `Sonde ESP (SHT40)` |
| Température envoyée à la clim | `aircon16/text_sensor/temperature_envoyee_a_la_clim/state` | — | texte |
| Consigne lue | `aircon16/sensor/setpoint/state` | — | °C |
| État du bus | `aircon16/text_sensor/bus_status/state` | — | texte |
| Bus actif | `aircon16/binary_sensor/bus_alive/state` | — | `ON` / `OFF` |
| Dégivrage | `aircon16/binary_sensor/defrost_active/state` | — | `ON` / `OFF` |

Le nom de topic d'une entité = son nom en minuscules, espaces remplacés par
`_`. Vérifier avec MQTT Explorer (ou dans les logs du module) : c'est la
référence.

Les commandes passent toutes par le verrou « Aircon Control Enabled » : s'il
est sur `OFF`, le module ignore les ordres et reste en lecture seule.

## Messages de découverte

Topic : `homeassistant/<type>/<id>/config`, retenu par le broker, un par
entité. Ils portent un `unique_id` basé sur l'adresse MAC et un bloc
`device` commun (nom « Aircon16 », projet et version) qui regroupe toutes les
entités sous un seul appareil.

Pour retirer une entité fantôme (après renommage) : publier un message
**vide et retenu** sur son topic `config`.

## Jeedom

**Automatique** : installer le plugin *MQTT Discovery*, le relier au broker
de MQTT Manager, préfixe `homeassistant`. Redémarrer le module : l'équipement
et ses commandes sont créés. Si l'entité climat est mal traduite, utiliser
les entités simples `Mode`, `Fan Speed` et `Set Temperature`.

**Manuel (MQTT Manager)** : équipement avec le topic racine `aircon16`, puis
une commande *info* par topic `…/state` et une commande *action* par topic
`…/command`, avec la valeur à envoyer (ex. `Cool`, `22`, `ON`).

Les deux méthodes peuvent coexister, mais elles créent alors deux
équipements Jeedom pour la même clim : n'en garder qu'une.

## Home Assistant

Intégration MQTT active, découverte activée (préfixe `homeassistant`) :
l'appareil apparaît dans *Paramètres > Appareils et services > MQTT*.
Si l'intégration ESPHome (API native) est aussi configurée pour ce module,
la désactiver pour éviter les entités en double.

## Programmation hebdomadaire

| Info | Topic état | Topic commande | Valeurs |
|------|-----------|----------------|---------|
| Programmation (active / veille) | `aircon16/switch/programmation/state` | `aircon16/switch/programmation/command` | `ON` (PROG), `OFF` (STBY) |
| État de la programmation | `aircon16/sensor/prog_etat/state` | — | `Active`, `Veille`, `Indisponible` |
| Hors plage : mode | `aircon16/select/prog_hors_plage_mode/state` | `aircon16/select/prog_hors_plage_mode/command` | `Off`, `Auto`, `Chaud`, `Froid`, `Deshu`, `Ventil` |
| Hors plage : consigne | `aircon16/number/prog_hors_plage_consigne/state` | `aircon16/number/prog_hors_plage_consigne/command` | 16–30 |

Les plannings (`Prog Lun` … `Prog Dim`) se règlent depuis la page web de l'ESP, onglet « Programmation ».

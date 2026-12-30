# MustardOS pour Home Assistant

Intégration personnelle pour Home Assistant qui suit une console de jeu portable tournant sous [MustardOS](https://muos.dev/) : état en temps réel (en jeu, dans les menus, éteinte), batterie, temps de jeu, lancements, jeux les plus joués, stockage, Wi‑Fi, et deux cartes Lovelace pour le tableau de bord.

L'intégration ne fait que **lire** le tableau de bord web de la console (aucune commande n'est envoyée à la console).

## Fonctionnalités

**Capteurs** (sur l'appareil « console ») :

- Batterie (pourcentage et tension), température, signal Wi‑Fi
- Version de MustardOS, date du dernier démarrage
- Temps de jeu, nombre de lancements, nombre de titres, jeu le plus joué
- Stockage (un capteur par support)

**Capteurs binaires** :

- Connectivité (la console répond ou non)
- En charge
- En jeu

**Cartes Lovelace** (ajoutées automatiquement au tableau de bord) :

- `mustardos-card` : carte complète (jeu en cours, temps de jeu, jeux les plus joués, stockage)
- `mustardos-mini-card` : version compacte

Interface en français et en anglais.

### Aperçu

![Aperçu des cartes MustardOS : console en jeu, dans les menus, éteinte, et mini-carte, en thème clair et sombre](docs/images/apercu-cartes.png)

## Prérequis

- Home Assistant récent (le code utilise l'API de configuration par entrée et le découvrement DHCP)
- Une console tournant sous MustardOS, sur le même réseau que Home Assistant
- Le **Web Dashboard** activé dans les réglages *Web Services* de la console, et la console allumée

## Installation

### Via HACS

1. Dans HACS, ouvrez **Intégrations → menu ⋮ → Dépôts personnalisés**.
2. Ajoutez `https://github.com/jraffard/ha_mustardOS`, avec la catégorie **Intégration**.
3. Installez **MustardOS**, puis redémarrez Home Assistant.
4. Allez dans **Paramètres → Appareils et services → Ajouter une intégration**, cherchez **MustardOS** et saisissez l'adresse IP de la console.

Les mises à jour apparaîtront dans HACS à chaque nouvelle release.

### Manuelle

1. Copiez le dossier `custom_components/mustardos` de ce dépôt dans le dossier `custom_components` de votre installation Home Assistant :

   ```
   config/
   └── custom_components/
       └── mustardos/
           ├── __init__.py
           ├── manifest.json
           └── ...
   ```

2. Redémarrez Home Assistant.
3. Allez dans **Paramètres → Appareils et services → Ajouter une intégration**, puis cherchez **MustardOS**.
4. Saisissez l'adresse IP de la console, affichée sur son tableau de bord (par exemple `192.168.1.50`).

Si la console est détectée automatiquement sur le réseau (nom d'hôte `muos-*`), Home Assistant vous proposera directement de l'ajouter.

### Ajouter une carte au tableau de bord

Dans un tableau de bord en mode édition, ajoutez une carte personnalisée :

```yaml
type: custom:mustardos-card
```

Options disponibles pour `mustardos-card` :

| Option | Description |
| --- | --- |
| `device_id` | Identifiant de la console, si vous en avez plusieurs |
| `name` | Nom affiché sur la carte |
| `scene` | `auto` (suit le thème), `day` ou `night` |
| `show_top` | Affiche les jeux les plus joués (`true` / `false`) |
| `show_storage` | Affiche le stockage (`true` / `false`) |

Pour la version compacte, utilisez `type: custom:mustardos-mini-card`.

## Mise à jour

Remplacez le dossier `custom_components/mustardos` par la nouvelle version, puis redémarrez Home Assistant. La version est indiquée dans `manifest.json`.

## Dépannage

- **« No MustardOS dashboard answers at this address »** : vérifiez que la console est allumée, que le Web Dashboard est activé et que l'adresse IP est correcte. Les capteurs deviennent indisponibles tant que la console est éteinte, ce qui est normal.
- **Les capteurs n'apparaissent pas** : vérifiez que l'intégration a bien été ajoutée (Paramètres → Appareils et services) et consultez les journaux de Home Assistant pour le composant `mustardos`.

## Sources et remerciements

- **MustardOS** : firmware alternatif pour consoles portables. Site officiel : <https://muos.dev/> — dépôts GitHub : <https://github.com/MustardOS>
- **juju35** : [lien à compléter]

Ce projet n'est pas affilié à l'équipe MustardOS.

## Licence

Ce projet est distribué sous licence [MIT](LICENSE).

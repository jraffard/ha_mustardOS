# MustardOS for Home Assistant

A personal Home Assistant integration that tracks a handheld game console running [MustardOS](https://muos.dev/): real-time state (playing, in the menus, off), battery, playtime, launches, most played games, storage, Wi‑Fi, and two Lovelace cards for your dashboard.

The integration only **reads** the console's web dashboard. No command is ever sent to the console.

## Features

**Sensors** (on the "console" device):

- Battery (percentage and voltage), temperature, Wi‑Fi signal
- MustardOS version, last boot date
- Playtime, number of launches, number of titles, most played game
- Storage (one sensor per storage device)

**Binary sensors**:

- Connectivity (whether the console answers)
- Charging
- Playing
- Overheating (temperature above the alert threshold)
- Storage full (a storage device above the alert threshold)

**Lovelace cards** (added automatically to the frontend):

- `mustardos-card`: full card (current game, playtime, most played games, storage, alerts)

The cards show alerts for the temperature, the battery and the storage. By default: temperature above 85 °C, battery at 20 % or less (while not charging), and for each storage device a warning from 80 % used and an alert above 90 %.

The temperature and storage thresholds can be changed in **Settings → Devices & services → MustardOS → Configure**. The battery threshold is fixed at 20 %.
- `mustardos-mini-card`: compact version, with the alerts as small pills

The interface is available in French and English.

### Preview

![MustardOS card preview: console playing, in the menus, off, and mini card, in light and dark themes](docs/images/apercu-cartes.png)

## Requirements

- Home Assistant 2025.4 or newer (the code uses config entry options and the entity platform helpers of that version)
- A console running MustardOS, on the same network as Home Assistant
- The **Web Dashboard** enabled in the console's *Web Services* settings, and the console switched on

## Installation

### Via HACS

1. In HACS, open **Integrations → ⋮ menu → Custom repositories**.
2. Add `https://github.com/jraffard/ha_mustardOS`, with the category **Integration**.
3. Install **MustardOS**, then restart Home Assistant.
4. Go to **Settings → Devices & services → Add integration**, search for **MustardOS** and enter the console's IP address.

Updates will appear in HACS with each new release.

### Manual

1. Copy the `custom_components/mustardos` folder from this repository into the `custom_components` folder of your Home Assistant installation:

   ```
   config/
   └── custom_components/
       └── mustardos/
           ├── __init__.py
           ├── manifest.json
           └── ...
   ```

2. Restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration**, then search for **MustardOS**.
4. Enter the console's IP address, shown on its dashboard (for example `192.168.1.50`).

If the console is detected automatically on the network (hostname `muos-*`), Home Assistant will offer to add it directly.

### Adding a card to your dashboard

In a dashboard in edit mode, add a custom card:

```yaml
type: custom:mustardos-card
```

Options for `mustardos-card`:

| Option | Description |
| --- | --- |
| `device_id` | Console identifier, if you have several |
| `name` | Name shown on the card |
| `scene` | `auto` (follows the theme), `day` or `night` |
| `show_top` | Show the most played games (`true` / `false`) |
| `show_storage` | Show storage (`true` / `false`) |

For the compact version, use `type: custom:mustardos-mini-card`.

## Updating

Replace the `custom_components/mustardos` folder with the new version, then restart Home Assistant. The version is listed in `manifest.json`.

## Troubleshooting

- **"No MustardOS dashboard answers at this address"**: check that the console is switched on, that the Web Dashboard is enabled and that the IP address is correct. Sensors become unavailable while the console is off, which is normal.
- **Sensors don't appear**: check that the integration was added (Settings → Devices & services) and look at the Home Assistant logs for the `mustardos` component.

## Sources and acknowledgements

- **MustardOS**: alternative firmware for handheld consoles. Official website: <https://muos.dev/> — GitHub organisation: <https://github.com/MustardOS>
- **juju35**: <https://github.com/juju35>

This project is not affiliated with the MustardOS team.

## License

This project is distributed under the [MIT License](LICENSE).

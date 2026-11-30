#!/usr/bin/env python3
import gzip
import urllib.request
import xml.etree.ElementTree as ET
import os
import sys

# Mapping: (target_tvg_id, source_feed, source_channel_id, display_name)
CHANNEL_MAP = [
    # 🇬🇷 Εθνικά Κανάλια
    ("mega", "greektv", "mega", "MEGA HD"),
    ("mega.news", "GR1", "MEGA.NEWS.HD.gr", "MEGA NEWS HD"),
    ("ant1", "greektv", "ant1", "ANT1 HD"),
    ("alpha", "greektv", "alpha", "ALPHA HD"),
    ("star", "greektv", "star", "STAR HD"),
    ("star.int", "greektv", "star", "STAR International"),
    ("skai", "greektv", "skai", "SKAI HD"),
    ("open", "greektv", "open", "OPEN BEYOND HD"),
    ("mak.tv", "GR1", "MAK.TV.HD.gr", "MAK TV HD"),
    ("ert1", "greektv", "ert1", "ERT 1 HD"),
    ("ert2", "greektv", "ert2", "ERT 2 HD"),
    ("ert3", "greektv", "ert3", "ERT 3 HD"),
    ("ertnews", "greektv", "ertnews", "ERT NEWS HD"),
    ("euronews.greek", "GR1", "Euronews.Greek.gr", "Euronews Greek HD"),
    ("ertworld", "greektv", "ertworld", "ERT Cosmos HD"),
    ("vouli", "greektv", "vouli", "ΒΟΥΛΗ ΤΗΛΕΟΡΑΣΗ HD"),
    ("action24", "greektv", "action24", "Action 24 HD"),
    ("kontra", "greektv", "kontra", "Kontra Channel"),

    # ⚽ Αθλητικά
    ("ertsports", "greektv", "ertsports", "ERT Sports 1 HD"),
    ("ertsports2", "greektv", "ertsports2", "ERT Sports 2 HD"),
    ("ertsports3", "greektv", "ertsports3", "ERT Sports 3 HD"),
    ("ertsports4", "greektv", "ertsports4", "ERT Sports 4 HD"),

    # 🧸 Παιδικά
    ("ducktv", "greektv", "ducktv", "Duck TV HD"),

    # 🇨🇾 Κυπριακά
    ("rikhd", "greektv", "rikhd", "RIK Sat HD"),
    ("ant1cy", "greektv", "ant1cy", "ANT1 Cyprus HD"),
    ("sigma.cy", "CY1", "Sigma.cy", "Sigma Live HD"),
    ("omega.cy", "CY1", "OMEGA.cy", "Omega TV Cyprus HD"),
    ("vergina.cy", "CY1", "Vergina.TV.cy", "Vergina Cyprus"),

    # 📡 Περιφερειακά
    ("naftemporiki", "greektv", "Naftemporikitv", "Naftemporiki TV HD"),
    ("onechannel", "GR1", "One.Channel.HD.gr", "One Channel HD"),
    ("bluesky", "greektv", "bluesky", "Blue Sky TV"),
    ("alert", "GR1", "ALERT.gr", "Alert TV"),
    ("hightv", "greektv", "hightv", "High TV"),
    ("epsilon", "greektv", "epsilon", "Epsilon TV"),
    ("tv100", "greektv", "tv100", "TV 100 Θεσσαλονίκης"),
    ("vergina.gr", "GR1", "ΒΕΡΓΙΝΑ.gr", "Vergina TV"),
    ("pellatv", "greektv", "pellatv", "Pella TV"),
    ("star.kentrikis", "GR1", "Star.Kentrikis.Ellados.gr", "Star Kentrikis Elladas HD"),
    ("krititv", "greektv", "krititv1", "Kriti TV HD"),
    ("creta", "greektv", "creta", "Creta TV"),
    ("neatv", "greektv", "neatvcrete", "Nea Tileorasi Kritis HD"),
    ("ionian", "GR1", "Ionian.TV.gr", "Ionian TV HD"),
    ("lepanto", "GR1", "LEPANTO.ΤΗΛΕΟΡΑΣΗ.gr", "Lepanto TV"),
    ("besttv", "greektv", "besttv", "Best TV Πελοποννήσου"),
    ("astratv", "greektv", "astratv", "Astra TV Θεσσαλίας"),
    ("trt", "GR1", "TRT.gr", "TRT Θεσσαλίας"),
    ("acheloos", "GR1", "ΑΧΕΛΩΟΣ.gr", "Acheloos TV"),
    ("corfutv", "greektv", "corfutv", "Corfu Channel"),
    ("centertv", "greektv", "centertv", "Center TV Καβάλας"),
    ("enachannel", "GR1", "ENA.Channel.gr", "ENA Channel Καβάλας"),
    ("deltatv", "greektv", "deltatv", "Delta TV Θράκης"),
    ("aigaiotv", "greektv", "aigaiotv", "Aigaio TV"),
    ("aeolos", "greektv", "aeolos", "Aeolos TV Λέσβου"),
    ("syrostv1", "greektv", "syrostv1", "Syros TV1"),

    # 🎵 Μουσικά & Θρησκευτικά
    ("panik", "GR1", "Panik.TV.gr", "Panik TV HD"),
    ("4e", "GR1", "4E.gr", "4E Εκκλησιαστική Τηλεόραση")
]

SOURCES = {
    "greektv": "https://ext.greektv.app/epg/epg.xml.gz",
    "GR1": "https://epgshare01.online/epgshare01/epg_ripper_GR1.xml.gz",
    "CY1": "https://epgshare01.online/epgshare01/epg_ripper_CY1.xml.gz"
}

def fetch_and_parse(name, url):
    print(f"Fetching {name} from {url}...")
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=30) as resp:
        content = resp.read()
    xml_data = gzip.decompress(content)
    return ET.fromstring(xml_data)

def main():
    trees = {}
    for name, url in SOURCES.items():
        try:
            trees[name] = fetch_and_parse(name, url)
            print(f"Successfully loaded {name}")
        except Exception as e:
            print(f"Error loading {name}: {e}", file=sys.stderr)

    tv_root = ET.Element('tv', {
        'generator-info-name': 'Greek-IPTV-Unified-EPG',
        'generator-info-url': 'https://github.com/skarveem/greek-iptv'
    })

    # Add channel elements
    for target_id, _, _, display_name in CHANNEL_MAP:
        ch_el = ET.SubElement(tv_root, 'channel', id=target_id)
        dn_el = ET.SubElement(ch_el, 'display-name')
        dn_el.text = display_name

    # Add programmes
    counts = {}
    for target_id, src_name, src_id, d_name in CHANNEL_MAP:
        if src_name not in trees:
            continue
        tree = trees[src_name]
        progs = tree.findall(f"./programme[@channel='{src_id}']")
        for p in progs:
            new_p = ET.SubElement(tv_root, 'programme', {
                'channel': target_id,
                'start': p.attrib.get('start', ''),
                'stop': p.attrib.get('stop', '')
            })
            for child in p:
                new_child = ET.SubElement(new_p, child.tag, child.attrib)
                new_child.text = child.text
        counts[target_id] = len(progs)

    output_path = os.path.join(os.path.dirname(__file__), "..", "epg.xml.gz")
    raw_xml = ET.tostring(tv_root, encoding='utf-8', xml_declaration=True)
    with gzip.open(output_path, "wb", compresslevel=9) as f:
        f.write(raw_xml)

    print(f"\nCreated {output_path}")
    print(f"Channels: {len(CHANNEL_MAP)}")
    print(f"Total Programmes: {sum(counts.values())}")
    print(f"File size: {os.path.getsize(output_path) / 1024:.1f} KB")

if __name__ == '__main__':
    main()

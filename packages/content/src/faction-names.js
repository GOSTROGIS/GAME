// The scene manifests verify the original ledgers byte for byte.
// Keep their identifiers and historical names while presenting the current ones.
const names = new Map([
  ["ember_ledger", "The Hearthmere Roll"],
  ["bell_wardens", "Wardens of the Dusk Bell"],
  ["reed_sisters", "Sisters of the Drowned Parish"],
  ["cinder_compact", "The Black Kiln Compact"],
  ["exact_word", "The Abbey of the Last Clause"],
  ["unwritten_roads", "The Far Mile Survey"],
  ["grave_tithe", "The Company of Unclaimed Dead"],
  ["lucent_synod", "Synod of the First Light"],
  ["charnel_night", "Princes of the Living Dark"],
  ["league_of_remaining_hands", "The Common League"],
]);

export function currentFaction(faction) {
  const name = names.get(faction.id);
  return name ? Object.freeze({ ...faction, name }) : faction;
}

// The Far Mile Survey is a single office. Its surveyors keep escape routes
// off the official maps. The princes took their title in the first shelters.
export function currentFactionProse(text) {
  return text
    .replace("The Unwritten Roads deny", "The Far Mile Survey denies")
    .replace("Unwritten Roads forget locations deliberately", "Far Mile surveyors deliberately forget locations")
    .replace("The Charnel Night began as shelters built from bodies when ordinary architecture stopped surviving the dark.", "The first Princes of the Living Dark ruled shelters built from bodies. In those days nothing made of wood or stone survived the night.")
    .replace("The Charnel Night tries", "The Princes of the Living Dark try")
    .replace("taking Grave Tithe payments", "taking payment from the Company of Unclaimed Dead")
    .replace("a Grave Tithe runner", "a runner for the Company of Unclaimed Dead");
}

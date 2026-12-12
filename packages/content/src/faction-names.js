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

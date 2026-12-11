export interface InfirmaryFaction {
  readonly id: string;
  readonly name: string;
  readonly ethos: string;
  readonly publicGoal: string;
  readonly hiddenConflict: string;
}

export interface InfirmaryCharacter {
  readonly id: string;
  readonly name: string;
  readonly factionId: string;
  readonly role: string;
  readonly trustedId: string;
  readonly desire: string;
  readonly secret: string;
  readonly tie: string;
  readonly reverseTie: string;
}

export declare const INFIRMARY_FACTION: InfirmaryFaction;
export declare const INFIRMARY_CAST: readonly InfirmaryCharacter[];
export declare const INFIRMARY_STORY: {
  readonly title: string;
  readonly opening: string;
  readonly choice: string;
  readonly consequence: string;
};

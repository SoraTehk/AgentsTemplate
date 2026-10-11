# 1_Interaction

How a player finds and uses things in the world: Lyra's `IInteractableTarget` design, and the abilities that scan
for targets and trigger what they offer.

**Status:** done

## Docs

This file is Interaction's index, as the project index is the repository's. Each doc here adds to the root doc
with the same number, which still applies. A number missing here has nothing of its own yet.

| Doc | Holds | Read when |
| --- | --- | --- |
| [3_CONVENTIONS](3_CONVENTIONS.md) | Its vocabulary, and rules for its code only | Before writing or reviewing its code |

## Contract

Paths are under `Source/LyraGame/Interaction/` unless they say otherwise.

- `IInteractableTarget` (`IInteractableTarget.h:41`) makes an actor or an actor component interactable
  (`InteractionStatics.cpp:38-53`). It is native only (`CannotImplementInterfaceInBlueprint`, `IInteractableTarget.h:34`):
  - `GatherInteractionOptions` (`:47`) offers options to the querying avatar through the builder it is given.
  - `CustomizeInteractionEventData` (`:50`), optional, edits the gameplay event before the option's ability fires.
- `FInteractionOption` (`InteractionOption.h:14`) is one thing the player can do: its text, sub-text and widget
  class, and either an ability to grant the avatar (`InteractionAbilityToGrant`, `:38`) or one already on the target's
  ability system (`TargetAbilitySystem`, `TargetInteractionAbilityHandle`, `:46`, `:50`).
- `FInteractionQuery` (`InteractionQuery.h:12`) says who is asking: the avatar, its controller, and optional data.
- `IInteractionInstigator` (`IInteractionInstigator.h:24`) is the hook for choosing between several options
  (`ChooseBestInteractionOption`, `:30`).
- Gameplay tags: `Ability.Interaction.Activate` triggers the chosen option's ability
  (`Abilities/LyraGameplayAbility_Interact.cpp:18`); `Ability.Interaction.Duration.Message` (`:19`) carries
  `FLyraInteractionDurationMessage` (`LyraInteractionDurationMessage.h:14`) for timed interactions.
- Collision: a target is found only if it overlaps `Lyra_TraceChannel_Interaction`
  (`Source/LyraGame/Physics/LyraCollisionChannels.h:12`), as the `Interactable_*` profiles in
  `Config/DefaultEngine.ini:190-191` do.

## How it works

Open `ULyraGameplayAbility_Interact` first (`Abilities/LyraGameplayAbility_Interact.h:23`). It activates on spawn,
one instance per actor, locally predicted (`.cpp:24-26`).

1. **Server, grant.** On the authority the ability starts `UAbilityTask_GrantNearbyInteraction` (`.cpp:34-37`).
   Every `InteractionScanRate` (0.1 s) it overlaps a sphere of `InteractionScanRange` (500) on the interaction
   channel (`.h:49-52`, `Tasks/AbilityTask_GrantNearbyInteraction.cpp:59`), gathers each target's options
   (`:71-75`) and gives the avatar each option's `InteractionAbilityToGrant`, once per class (`:78-89`). The ability
   is therefore on the avatar before the player aims at the target.
2. **Owning client, find.** A wait task such as `UAbilityTask_WaitForInteractableTargets_SingleLineTrace`
   (`Tasks/AbilityTask_WaitForInteractableTargets_SingleLineTrace.h:24`) traces from the camera, clipped to the
   ability's range (`Tasks/AbilityTask_WaitForInteractableTargets.cpp:36-86`), every scan interval
   (`..._SingleLineTrace.cpp:34`). It keeps the options whose ability can activate (`AbilityTask_WaitForInteractableTargets.cpp:107-150`)
   and broadcasts `InteractableObjectsChanged` when they change (`:174-178`).
3. **Owning client, show.** `UpdateInteractions` (`Abilities/LyraGameplayAbility_Interact.cpp:41`) replaces the
   indicator widgets with one per option, the option's widget class or the ability's default (`:53-67`).
4. **Trigger.** `TriggerInteraction` (`:78`) takes the first option (`:88`), builds an `Ability.Interaction.Activate`
   event, lets the target customize it (`:103`), and triggers the option's ability on the target's ability system
   (`:114-120`).

**In use:** `ALyraWorldCollectable`
(`Plugins/GameFeatures/ShooterCore/Source/ShooterCoreRuntime/Public/LyraWorldCollectable.h:19`) offers one option
set in the editor (`Private/LyraWorldCollectable.cpp:15-18`). The Blueprint side, `GA_Interact`,
`GA_Interaction_Collect`, `GA_Interaction_Sit`, `B_InteractableChair`, `B_InteractableRock` and
`W_InteractionPrompt`, is in `Plugins/GameFeatures/ShooterExplorer/Content/`: inspect it in the editor.

## Gotchas

- Nothing calls `ChooseBestInteractionOption`: `TriggerInteraction` always takes `CurrentOptions[0]`
  (`Abilities/LyraGameplayAbility_Interact.cpp:88`). Choosing between options needs code that calls the instigator.
- Granted abilities stay for the task's lifetime: the cache only grows, and `OnDestroy` only clears the timer
  (`Tasks/AbilityTask_GrantNearbyInteraction.cpp:39-47`, `:83-89`).
- A target that is neither an actor nor a component reaches `unimplemented()` (`InteractionStatics.cpp:29-32`).
- No automated tests cover it.

## Layout

```text
Source/LyraGame/Interaction/             the interfaces, option and query types, UInteractionStatics
Source/LyraGame/Interaction/Abilities/   the interact ability and its targeting actor
Source/LyraGame/Interaction/Tasks/       the grant and wait-for-targets ability tasks
Plugins/GameFeatures/ShooterExplorer/Content/Interact/   Blueprint interaction abilities
```

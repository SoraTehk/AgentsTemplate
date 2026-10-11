# 3_Conventions: Interaction

## Vocabulary

**Always** use these terms in its code, comments, logs and docs; **never** a synonym.

| Term | In the code | Meaning |
| --- | --- | --- |
| Interactable target | an actor or component implementing `IInteractableTarget` | Something that offers interaction options |
| Interaction option | `FInteractionOption` | One thing the player can do with a target, with its prompt and ability |
| Interaction query | `FInteractionQuery` | Who is asking: the avatar and its controller |
| Instigator | `IInteractionInstigator` | The optional chooser between several options |

## Rules

- **Always** offer options through `FInteractionOptionBuilder::AddInteractionOption`
  (`Source/LyraGame/Interaction/IInteractableTarget.h:22`): it stamps the target on each option. **Never** add to the
  options array another way.
- **Always** give a new interactable a collision profile that overlaps `Lyra_TraceChannel_Interaction`, or the scans
  never find it.

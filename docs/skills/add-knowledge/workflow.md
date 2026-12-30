# add-knowledge workflow

```mermaid
flowchart TD
    A["User asks to save, remember, or add knowledge"] --> B["Search existing knowledge<br/>kb-okf search<br/>cwd=/Users/ansidev/projects/kb<br/>limit=1"]
    B --> C{"Any result?"}
    C -- "No" --> D["Create a new document"]
    C -- "Yes" --> E["Use results[0].path<br/>to update the existing document"]
    D --> F["Resolve the KB project slug<br/>from the coding repo name"]
    E --> F
    F --> G["Check the target folder<br/>and follow sibling naming"]
    G --> H["Write or edit using a path<br/>relative to the KB content dir"]
    H --> I["Verify the saved document"]
    I --> J["Run kb-okf lint"]
    J --> K{"Diagnostics?"}
    K -- "Yes" --> L["Fix every diagnostic<br/>and lint again"]
    L --> J
    K -- "No" --> M["Finish"]
    F -. "No matching project slug" .-> N["Ask user for the KB project slug"]
```

# Motion Prompt: UI component names

English source snapshot by Shohei Ohtaki; MIT licensed. These are external examples,
not Taketwo instructions or verified generation results. Read only the selected entry.

The **short ask** is a quick cue; the **full prompt** includes mechanics and timing.
Each **code** file requires its pack [kit](kits/ui.js). Original upstream code
comments and occasional bilingual name labels are preserved; no Japanese edition is bundled.

| ID | Technique | Short ask | Original source |
|---|---|---|---|
| 049 | Modal dialog | When the delete button is pressed, show a confirmation in a modal dialog. Dim the page about 40% and fade it in over 0.3 s with a slight scale-up. | [Full prompt](prompts/049.txt) · [Code](elements/049.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#049) |
| 050 | Drawer (Off-canvas) | Open a drawer from the left when the menu button is pressed: 40% of the screen wide, sliding in over 0.4 s, with the page slightly dimmed. | [Full prompt](prompts/050.txt) · [Code](elements/050.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#050) |
| 051 | Bottom sheet | Show the details in a bottom sheet when "View details" is tapped: 40% of the screen tall, rising over 0.4 s, closing when dragged down. | [Full prompt](prompts/051.txt) · [Code](elements/051.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#051) |
| 052 | Accordion | Make the FAQ an accordion: the clicked item opens over 0.35 s and its arrow turns 180°. | [Full prompt](prompts/052.txt) · [Code](elements/052.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#052) |
| 053 | Dropdown (select) | Make the prefecture field a dropdown: open the options below it in 0.25 s and close it with the value filled in once one is picked. | [Full prompt](prompts/053.txt) · [Code](elements/053.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#053) |
| 054 | Tooltip | Add a tooltip to the "?" icon: show the note above it 0.2 s after hover, and hide it when the cursor leaves. | [Full prompt](prompts/054.txt) · [Code](elements/054.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#054) |
| 055 | Popover | Attach a popover to the "Details" button: clicking opens a small panel to its right over 0.3 s, and OK closes it. | [Full prompt](prompts/055.txt) · [Code](elements/055.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#055) |
| 056 | Toast notification | After saving, show "Saved" as a toast at the bottom right: slide it in from the right in 0.35 s and dismiss it automatically after 2 s. | [Full prompt](prompts/056.txt) · [Code](elements/056.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#056) |
| 057 | Tabs | Put three tabs at the top of the pricing page. On click, slide the underline over 0.25 s and cross-fade the content in 0.2 s. | [Full prompt](prompts/057.txt) · [Code](elements/057.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#057) |
| 058 | Carousel | Turn the top images into a carousel: the right arrow moves one slide in 0.4 s, with position dots below. | [Full prompt](prompts/058.txt) · [Code](elements/058.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#058) |
| 059 | Toggle switch | Put a toggle switch on each notification setting: the knob slides in 0.2 s and the track turns blue when on. | [Full prompt](prompts/059.txt) · [Code](elements/059.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#059) |
| 060 | Segmented control | Put a Day / Week / Month segmented control above the chart: the selected background slides over 0.25 s and the chart changes with it. | [Full prompt](prompts/060.txt) · [Code](elements/060.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#060) |
| 061 | Filter chips | Add filter chips above the list: a clicked chip gets a check mark and turns blue, and the list filters within 0.15 s. | [Full prompt](prompts/061.txt) · [Code](elements/061.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#061) |
| 062 | Range slider | Make the price filter a range slider with two handles, showing each value in a bubble while it is dragged. | [Full prompt](prompts/062.txt) · [Code](elements/062.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#062) |
| 063 | Stepper (+/−) | Make the quantity field a stepper: + and − change it by one, and the number pops slightly for 0.25 s on each press. | [Full prompt](prompts/063.txt) · [Code](elements/063.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#063) |
| 064 | Pagination | Add pagination under the search results: the current page is a blue circle that moves in 0.2 s on click, and the list is replaced. | [Full prompt](prompts/064.txt) · [Code](elements/064.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#064) |
| 065 | Hamburger menu | Put a hamburger menu at the right of the mobile header: on tap, morph the three lines into × in 0.3 s and drop the menu down from the top. | [Full prompt](prompts/065.txt) · [Code](elements/065.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#065) |
| 066 | Breadcrumbs | Add breadcrumbs above the article: "Home › Courses › Web design", with the current page in bold and not linked. | [Full prompt](prompts/066.txt) · [Code](elements/066.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#066) |
| 067 | Mega menu | Give "Products" in the header a mega menu: on hover, drop a full-width panel in 0.25 s with three columns of links and an image. | [Full prompt](prompts/067.txt) · [Code](elements/067.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#067) |
| 068 | Step indicator | Add a step indicator above the sign-up form with four steps: Details, Review, Payment, Done; completed steps show a check. | [Full prompt](prompts/068.txt) · [Code](elements/068.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#068) |
| 069 | Skeleton screen | While the list loads, show a skeleton screen: grey blocks in the shape of the content, with a shine sweeping left to right every 0.9 s. | [Full prompt](prompts/069.txt) · [Code](elements/069.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#069) |
| 070 | Spinner | While sending, show a spinner over the form, turning a little over once per second, then replace it with a blue check when done. | [Full prompt](prompts/070.txt) · [Code](elements/070.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#070) |
| 071 | Badge | Add a badge to the bell in the header to show the unread count: it pops for 0.3 s each time the count goes up and disappears when opened. | [Full prompt](prompts/071.txt) · [Code](elements/071.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#071) |
| 072 | Empty state | When the list is empty, show an empty state: a line icon, "Nothing here yet" and an add button, fading in over 0.35 s. | [Full prompt](prompts/072.txt) · [Code](elements/072.txt) · [Demo](https://showheyohtaki.github.io/motion-prompt/#072) |

Source: [pinned commit](https://github.com/showheyohtaki/motion-prompt/tree/770eefb7091cc725ab0eb6d4ef5cbf28b28e282c).
See [adaptation notes](../technique-notes.md) before carrying demo-specific values into a shot.

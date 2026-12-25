# Xianyu Listing Verification and Login Watches

## When this applies

- Apply this correction alongside the base marketplaces skill whenever the market is Xianyu on goofish.com, and most strictly for paired or variant-sensitive goods such as car parts, where the wrong variant, side or colour is worthless to the user.

- Lock the hard requirements before searching, including exact variant, colour, fitment by year and trim, installation limits such as plug and play with no coding, condition limits and the total budget. Restate the locked set whenever the user changes one requirement, and drop candidates that only met the superseded set.

## Verify a listing before presenting it

- Verify from the listing photos, description and selectable options together, never from the title or search result alone. Confirm the pictured variant is the variant for sale, whether the price covers a left and right pair or a single piece, the colour, the fitment and any coding, rewiring or extra module the install needs.

- Label any point the listing does not establish as still to confirm with the seller. Present only fully verified listings as meeting the requirements, and say plainly when none do instead of promoting the closest unverified one.

- Treat cloned listings as a bait signal. The same copy and photos repeated at many prices, a headline price far below the pair market, a pair in the title with a single piece in the options, and shipping left to private chat or free only in some regions all mean the headline price is not yet a real total.

- Do the arithmetic on single-piece bait prices instead of discarding them unread. A low single price can still work when twice the single price plus shipping stays inside budget and both sides in the same colour and batch can actually be ordered, and it fails when sides cannot be chosen or the pair total passes a verified pair listing.

- Hold the budget as a cap on the pair total including shipping unless the user calls it negotiable. Show an over-budget listing only as an over-budget reference, never as a recommendation that rests on haggling it down.

- Check memory and the tracked item for listings and sellers the user has already rejected before every new round, watch run and follow-up message. Never present a rejected listing again, and recheck that a candidate is still listed before urging the user to enquire about it.

- Get the seller to confirm in writing before any payment every point the listing left unproven, plus defects such as broken mounts, cracks, repairs or water ingress, with connector and part number photos where fitment turns on them. Ask the user before messaging a seller or ordering, and prepare the exact questions so approval is one decision.

## Handle Xianyu login and watches

- Expect the web login to expire between sessions, including overnight, and expect a password plus a text message code even when a login is saved. Batch every pending Xianyu search into one logged-in session instead of opening the site again for each question.

- Expect unattended and background runs to draw a stronger check than an interactive login, up to scanning a code with the phone app and face verification that only the user can complete. Do not promise that a scheduled watch will complete its search.

- Stop a run that hits a login or face check, record that the search did not happen, and never report it as finding no stock. Tell the user once what blocked it, then skip later runs quietly until they restore the login instead of prompting again on each run.

- Keep watch frequency as low as the user's urgency allows, and offer to lower it when checks keep escalating. Alert only on a new listing that is verified against every hard requirement and inside budget, and record alerted listings so the same one is never alerted twice.

- Never mimic a human login or work around the platform risk controls. When the user asks for that, say in the same message why it is out and give the workable routes, such as the user completing the app scan and face check once, lowering the watch frequency, or the user sending listing links from the app for verification without a web login.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [Xianyu](https://www.goofish.com/) for used goods in China. Carry the locked requirements, the pair total budget and the rejected listings into `browser.browse`, and have the task return photo, option, fitment and shipping evidence for each candidate rather than headline prices.

## Alternatives for better results

- Compare a new aftermarket part on a retail platform to anchor the real pair price before judging whether a used listing is a bargain or bait.

- Wait and watch for a private seller listing when the target price is a clearance price rather than the going rate, and say that the wait is the strategy instead of widening the requirements silently.

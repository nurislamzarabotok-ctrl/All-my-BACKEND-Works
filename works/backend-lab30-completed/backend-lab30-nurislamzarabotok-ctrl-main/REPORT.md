# Report, lab 30

**Name:** Nurislam
**Group:** PO-25

## Links

- My `web` PR: `web` branch merged into `main`
- My page on Render: `https://live-auction-nurislam.onrender.com/web/`

## In the browser

| # | What | What you saw |
|---|---|---|
| 1 | Log in: the status of `token` in **Network** | 200 |
| 2 | Wrong password: the message on the page | `401: Incorrect username or password` |
| 3 | An item titled `<b>hi</b>`: how does it look in the list? | Plain text `<b>hi</b>`, not bold |
| 4 | Two windows on one item: "Watching now" | `Watching now: 2` |
| 5 | Live Server page before part E: the Console error, first 10 words | `Access to fetch at 'http://127.0.0.1:8000/api/v1/auth/token' from origin 'http://127.0.0.1:5500' has been` |
| 6 | After part E: the method of the request just before the GET of your items list | `OPTIONS` |
| 7 | On your phone: did an action from the computer appear? | Yes, the new bid showed up right away |

## Questions

Why does the page send the history with `fetch` but new actions over the WebSocket? Two sentences.

Loading the old bids with `fetch` happens once when you open a lot and works well with regular HTTP and caching. New bids need to reach everyone watching the lot right away, so a WebSocket pushes them live without having to poll the server.

Bruno can call your API from any computer without CORS. So what does CORS protect, and whom? Two sentences.

CORS protects the user in their browser, not the API server itself. It stops other websites a person opens from silently calling your API and reading the responses with their own JavaScript.

A classmate says: "Let's use innerHTML, it's shorter." What would a user with the name `<img src=x onerror=...>` be able to do? One sentence.

They could run their own JavaScript in the browser of anyone who opens the page, steal their token from `sessionStorage`, and send requests as that user.

// Count practice. Same Hi-Lo values and 6 deck shoe as counting.py.
const RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"];
const SUITS = ["♠", "♥", "♦", "♣"];

function hiLo(rank) {
  const i = RANKS.indexOf(rank);
  return i <= 4 ? 1 : i <= 7 ? 0 : -1;
}

function newShoe(decks, random) {
  const cards = [];
  for (let d = 0; d < decks; d++)
    for (const suit of SUITS)
      for (const rank of RANKS) cards.push({ rank, suit });
  for (let i = cards.length - 1; i > 0; i--) {
    const j = Math.floor(random() * (i + 1));
    [cards[i], cards[j]] = [cards[j], cards[i]];
  }
  return cards;
}

const count = cards => cards.reduce((sum, c) => sum + hiLo(c.rank), 0);

if (typeof module !== "undefined") module.exports = { hiLo, newShoe, count };

if (typeof document !== "undefined") {
  const $ = s => document.querySelector(s);
  const face = $("#card"), status = $("#count-status"), form = $("#count-form"), box = $("#count-guess");
  const start = $("#count-start"), answer = $("#count-answer");
  const HAND = 20;
  let shoe = newShoe(6, Math.random), dealt = [], gap = 1000, streak = 0, timer;

  const plus = n => (n > 0 ? "+" : "") + n;
  const show = card => {
    face.className = "card" + (card && "♥♦".includes(card.suit) ? " red" : "") + (card ? "" : " back");
    face.textContent = card ? card.rank + card.suit : "";
    face.animate([{ opacity: 0.2 }, { opacity: 1 }], 120);
  };

  $("#count-speed").addEventListener("click", e => {
    const button = e.target.closest("button");
    if (!button) return;
    gap = +button.dataset.gap;
    for (const b of e.currentTarget.children) b.setAttribute("aria-pressed", b === button);
  });

  start.addEventListener("click", () => {
    clearInterval(timer);
    if (shoe.length < HAND) shoe = newShoe(6, Math.random);
    dealt = shoe.splice(0, HAND);
    let i = 0;
    start.disabled = true;
    form.hidden = true;
    answer.textContent = "";
    const deal = () => {
      if (i === HAND) {
        clearInterval(timer);
        show(null);
        status.textContent = "What's the count for those 20 cards?";
        form.hidden = false;
        start.disabled = false;
        box.value = "";
        box.focus();
        return;
      }
      show(dealt[i++]);
      status.textContent = `Card ${i} of ${HAND}`;
    };
    deal();
    timer = setInterval(deal, gap);
  });

  form.addEventListener("submit", e => {
    e.preventDefault();
    if (box.value.trim() === "") return;
    const truth = count(dealt);
    streak = +box.value === truth ? streak + 1 : 0;
    const high = dealt.filter(c => hiLo(c.rank) === 1).length, low = dealt.filter(c => hiLo(c.rank) === -1).length;
    answer.textContent = (streak ? `Right, ${plus(truth)}. ${streak} in a row.` : `Not quite, it was ${plus(truth)}.`)
      + ` ${high} cards counted +1 and ${low} counted -1.`;
    form.hidden = true;
    status.textContent = "Press Deal for 20 more.";
  });
}

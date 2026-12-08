let currentPlayerName = null;
function getPlayerSeatNumber(name) {
  const labels = document.querySelectorAll(".player_name_label");
  for (let label of labels) {
    if (label.textContent.trim() === name) {
      return parseInt(label.dataset.player);
    }
  }
  return null; 
}

class Welcome {
  constructor() {
    this.playerName = prompt("Welcome, enter your name");
    currentPlayerName = this.playerName;
    if (!this.playerName) return;

    const welcomeMessage = document.getElementById("welcome");
    welcomeMessage.textContent = `Welcome to BlackJack, ${this.playerName}!`;

    this.startSession();
  }

  async startSession() {
    try {
      await this.postJSON("/start", { players: 1, balance: 1000, name: this.playerName });
      const data = await this.fetchJSON("/state");
      const player = data.players.find(p => p.name === this.playerName);
      if (player) {
        document.querySelector("#balance .money").textContent = `$${player.balance}`;
        new ChipUI(player.balance, this.playerName);
      }
    } catch (err) {
      console.error("Error:", err);
      document.querySelector("#balance .money").textContent = "Error loading balance";
    }
  }

  fetchJSON(url) {
    return fetch(url).then(res => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.json();
    });
  }

  postJSON(url, payload) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    }).then(res => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return res.json();
    });
  }
}

new Welcome();

class Bets{
  constructor(playerName){
    this.playerName = playerName;
    this.totalBet =0;
  }

  placeBet(amount){
    this.totalBet += amount;
    document.querySelector("#bet .bet_amount").textContent = `$${this.totalBet}`;
  
    fetch("https://blackjackmachinelearning.store/bet", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ name: this.playerName, amount: amount })
  })

    .then(res => res.json())
    .then(data=> console.log("Bet confirmed:", data))
    .catch(err => console.error("Error placing bet:", err));
  }

  resetBet(){
    this.totalBet = 0;
    document.querySelector("#bet .bet_amount").textContent = `$0`;
  }
}

class ChipUI{
  constructor(currentBalance, playerName){
    this.playerName = playerName;
    this.betHandler = new Bets(playerName);
    this.currentBalance = currentBalance;
    this.lastBet = 0;
    this.history =[];

    this.initChipListeners();
    this.initActionButtons();
    this.updateChipStates();
    this.initBetZoneListeners();
    this.redoStack = [];
    this.doubleUsed = false;
  }

  initChipListeners(){
    document.querySelectorAll(".chip_wrapper").forEach(chip =>{
      chip.addEventListener("click", ()=>{
        if (this.bettingClosed) return;
        if (chip.classList.contains("disabled")) return;
        document.querySelectorAll(".chip_wrapper").forEach(c => c.classList.remove("selected"));
        chip.classList.add("selected");
        const amount = parseInt(chip.dataset.value);
        document.getElementById("message").classList.remove("rejected");
        
        if (this.betHandler.totalBet + amount > this.currentBalance) {
          alert("Insufficient balance!");
          return;
        }

        this.betHandler.placeBet(amount);
        this.selectedChipValue = amount;
        this.selectedChipImage = chip.querySelector("img").src;
        document.getElementById("message").classList.add("hidden");
        document.getElementById("deal_now_message").classList.remove("hidden");
        this.lastBet = amount;
        this.history.push(amount);
        const doubleButton = document.getElementById("double");
        doubleButton.style.display = "block";
        doubleButton.classList.add("active");
        this.doubleUsed = false;
        const undoButton = document.getElementById("undo");

        if (this.history.length > 0) {
          undoButton.classList.add("active");
        } 

        else {
          undoButton.classList.remove("active");
        }

        playSound("sound_chip");
      });
    });
  }

  initActionButtons(){
    document.getElementById("undo").addEventListener("click", ()=>{
      const undone = this.history.pop();
      playSound("sound_deal");
      
      if (!undone) return;
      
      if (undone) {
        this.redoStack.push(undone); 
        this.betHandler.totalBet -= undone;
        document.querySelector("#bet .bet_amount").textContent = `$${this.betHandler.totalBet}`;
        document.getElementById("redo").classList.add("active"); 
      }

      fetch("https://blackjackmachinelearning.store/undo", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({ name: this.playerName, amount: undone})
      });

      document.querySelectorAll(".chip_wrapper").forEach(c => c.classList.remove("selected"));
      
      if (undone){
        document.querySelector("#bet .bet_amount").textContent = `$${this.betHandler.totalBet}`;
      }

      if (this.history.length ===0){
        document.getElementById("double").classList.remove("active");
        this.doubleUsed = false;
      }
      
      if (this.history.length === 0) {
        document.getElementById("deal_now_message").classList.add("hidden");
        document.getElementById("message").classList.remove("hidden");
        document.getElementById("message").classList.remove("closed");
        document.getElementById("message").textContent = "PLEASE PLACE YOUR BETS";
      }
    });

    document.getElementById("redo").addEventListener("click", () => {
      const redoAmount = this.redoStack.pop();
      if (redoAmount) {
          this.betHandler.placeBet(redoAmount);
          this.history.push(redoAmount);
          this.lastBet = redoAmount;
          document.getElementById("double").style.display = "block";

      if (this.redoStack.length === 0) {
        document.getElementById("redo").classList.remove("active");
        }
      }
    });

    document.getElementById("double").addEventListener("click", () => {
      if (this.doubleUsed) return;
      const doubled = this.betHandler.totalBet;
      
      if (doubled > 0) {
        this.betHandler.placeBet(doubled);
        this.history.push(doubled);
        this.doubleUsed = true;
        document.getElementById("double").classList.remove("active");
      }
    });

  document.getElementById("deal").addEventListener("click", () => {
    const dealButton = document.getElementById("deal");
    const messageBox = document.getElementById("message");
    const hasMainBet = document.querySelector(".chip-slot img");
    
    if (!hasMainBet) {
    messageBox.textContent = "BETS NOT ACCEPTED";
    messageBox.classList.remove("hidden", "closed", "accepted", "dealing");
    messageBox.classList.add("rejected");
    document.getElementById("chip_UI").classList.remove("hidden");
    dealButton.classList.remove("hidden");
    return;
    }

  const balance = parseInt(document.querySelector("#balance .money").textContent.replace("$", ""));
  const totalBet = this.betHandler.totalBet;
  if (totalBet > balance) {
    messageBox.textContent = "BETS NOT ACCEPTED";
    messageBox.classList.remove("hidden", "closed", "accepted", "dealing");
    messageBox.classList.add("rejected");
    document.getElementById("chip_UI").classList.remove("hidden");
    dealButton.classList.remove("hidden");
    return;
  }

  playSound("sound_deal");
  dealButton.textContent = "✓";
  messageBox.textContent = "BETS CLOSED";
  messageBox.classList.remove("hidden");
  messageBox.classList.add("closed");
  document.getElementById("chip_UI").classList.add("hidden");
  document.getElementById("deal").classList.add("hidden");

  setTimeout(() => {
    messageBox.textContent = "BETS ACCEPTED";
    messageBox.classList.add("accepted"); 
    setTimeout(() => {
      messageBox.textContent = "DEALING";
    }, 2000);
  }, 2000);

  this.bettingClosed = true;
  document.querySelectorAll(".chip_wrapper").forEach(c => c.classList.add("disabled"));

  fetch("/deal", { method: "POST" })
  .then(res => res.json())
  .then(data => {
  animateShoe();
  insertRedCard();
  updateDummyDeck(); 
  const dealerCard = data.dealer[0];
  addCardToDealer(dealerCard);
  addCardToDealer("back"); 

  data.players.forEach((player, index) => {
    const seatNumber = index + 1;
    player.hand.forEach(card => addCardToPlayer(seatNumber, card));
    const isBlackjack = player.hand.length === 2 && player.total === 21;
    if (isBlackjack) {
      showPlayerActionIcon(seatNumber, "BJ.png");
    } 
    else {
      showPlayerActionIcon(seatNumber, "Wait.png");
    }
  });
  setTimeout(() => {
    const messageBox = document.getElementById("message");
    messageBox.textContent = "MAKE YOUR DECISION";
    messageBox.classList.remove("closed", "accepted", "dealing", "hidden");
    messageBox.classList.add("decision");
    document.getElementById("chip_UI").classList.add("hidden");
    document.getElementById("action_UI").classList.remove("hidden");
    }, 1500);
  })
  .catch(err => {
    console.error("Failed to deal cards:", err);
    messageBox.textContent = "Error dealing cards";
    messageBox.classList.remove("closed");
    });
  });
}

  updateChipStates(){
  document.querySelectorAll(".chip_wrapper").forEach(wrapper => {
    const value = parseInt(wrapper.dataset.value);
    wrapper.querySelector('.chip').classList.toggle("disabled", value > this.currentBalance);
    });
  }

  initBetZoneListeners(){
    document.querySelectorAll(".chip-slot").forEach(circle => {
      circle.addEventListener("click", async () => {
        if (this.bettingClosed || !this.selectedChipValue) return;
        if (circle.querySelector("img")) return;
        this.betHandler.placeBet(this.selectedChipValue);
        document.getElementById("message").classList.remove("rejected");
        circle.innerHTML = "";
        const chipImg = document.createElement("img");
        chipImg.src = this.selectedChipImage;
        chipImg.className = "chip tiny-chip";
        circle.appendChild(chipImg);
        playSound("sound_stack");
        document.getElementById("message").textContent = "Click DEAL NOW to begin";
        document.getElementById("message").classList.remove("hidden");
        document.getElementById("message").classList.remove("closed");
        await fetch('/bet', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
          name: this.playerName,
          amount: this.selectedChipValue,
          })
        });
        const data = await fetch('/state').then(res => res.json());
        const player = data.players.find(p => p.name === this.playerName);
        if (player) {
          document.querySelector('#balance .money').textContent = `$${player.balance}`;
        }
      });
    });
    document.querySelectorAll(".side_bet_left, .side_bet_right").forEach(button => {
      button.addEventListener("click", async () => {
        if (this.bettingClosed || !this.selectedChipValue || !this.selectedChipImage) return;
        if(button.querySelector("img")) return;
        const chipImg = document.createElement("img");
        chipImg.src = this.selectedChipImage;
        chipImg.className = "chip tiny-chip";
        button.appendChild(chipImg);
        playSound("sound_stack");
        const type = button.dataset.type;
        const seat = button.dataset.player;
        document.getElementById("message").textContent = "Click DEAL NOW to begin";
        document.getElementById("message").classList.remove("hidden");
        document.getElementById("message").classList.remove("closed");
        await fetch('/sidebet', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
          name: this.playerName,
          type: type, 
          seat: seat,
          amount: this.selectedChipValue
        })
      });
      alert(`${type} side bet placed for player ${seat}`);
      const response = await fetch('/state');
      const data = await response.json();
      document.querySelector('#balance .money').textContent = `$${data.balance}`;
      });
    });
  }
}

function addCardToPlayer(playerNumber, cardCode) {
  const cardArea = document.getElementById(`cards_player_${playerNumber}`);
  const card = document.createElement("div");
  card.className = "card";
  card.style.backgroundImage = `url('cards/${cardCode}.png')`; 
  cardArea.appendChild(card);
  const playerHand = [...cardArea.querySelectorAll(".card")].map(c => c.style.backgroundImage.match(/\/(\w+)\.png/)[1]);
  fetch("/calculate_score", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ hand: playerHand })
  })
  .then(res => res.json())
  .then(data => {
    document.querySelector(`#player_total_${playerNumber}`).textContent = `Total: ${data.total}`;
  });
}

function addCardToDealer(cardCode) {
  const cardArea = document.getElementById("dealer_cards");
  const card = document.createElement("div");
  card.className = "card";
  card.style.backgroundImage = `url('cards/${cardCode}.png')`;
  cardArea.appendChild(card);
  const visibleCards = [...cardArea.querySelectorAll(".card")]
  .filter(c => !c.style.backgroundImage.includes("back"))
  .map(c => c.style.backgroundImage.match(/\/(\w+)\.png/)[1]);
  
  if (visibleCards.length > 0) {
    fetch("/calculate_score", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ hand: visibleCards })
    })
    .then(res => res.json())
    .then(data => {
      const dealerTotalBox = document.getElementById("dealer_total");
      dealerTotalBox.textContent = `Total: ${data.total}`;
    });
  }
}

function animateShoe() {
  const shoe = document.getElementById('shoe');
  shoe.classList.add('animate');
  playSound("sound_shuffle");
  setTimeout(() => shoe.classList.remove('animate'), 200);
}

function playSound(id, volume = 1.0) {
  const audio = document.getElementById(id);
  if (!audio) return;
  audio.pause();
  audio.currentTime = 0;
  audio.volume = volume;
  audio.play().catch(e => console.warn(`Audio ${id} failed:`, e));
}

async function updateDummyDeck() {
  const response = await fetch('/penetration');
  const data = await response.json();
  const penetration = data.penetration;
  const container = document.getElementById("dummy_deck");
  container.innerHTML = "";
  const redCardIndex = Math.floor(312 * (1 - penetration));
  for (let i = 0; i < 312; i++) {
    const card = document.createElement("div");
    card.className = "deck_card";
    if (i === redCardIndex) card.classList.add("red_card");
    container.appendChild(card);
  }
}

function insertRedCard() {
  const redCard = document.getElementById("red_card");
  redCard.classList.add("inserted");
}

function resetRedCard() {
  const redCard = document.getElementById("red_card");
  redCard.classList.remove("inserted");
}

function resetRoundUI() {
  const chipUI = document.getElementById("chip_UI");
  const dealButton = document.getElementById("deal");
  const message = document.getElementById("message");
  const actionUI = document.getElementById("action_UI");
  const resultBox = document.getElementById("results");
  message.classList.remove("accepted", "dealing", "decision");
  chipUI.classList.remove("hidden");
  dealButton.classList.remove("hidden");
  message.textContent = "PLEASE PLACE YOUR BETS";
  message.classList.remove("closed");
  actionUI.classList.add("hidden");
  resultBox.textContent = "";
  resultBox.classList.add("hidden");
  resultBox.classList.remove("win", "lose");
}

document.addEventListener("DOMContentLoaded", () => {
  const btnStand = document.getElementById("button_stand");
  const btnHit = document.getElementById("button_hit");
  const btnDouble = document.getElementById("button_double");
  const btnSurrender = document.getElementById("button_surrender");
  const btnSplit = document.getElementById("button_split");
  
  btnHit.addEventListener("click", async () => {
    const seat = getPlayerSeatNumber(currentPlayerName);
    showDealingMessage();
    const response = await fetch("/hit", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: currentPlayerName })
    });

    const data = await response.json();
    const newCard = data.hand[data.hand.length - 1];
    if (seat) addCardToPlayer(seat, newCard);
    setTimeout(showDecisionMessage, 500);
    document.querySelectorAll(".player_action_icon").forEach(icon => {
    icon.style.display = "none";
    if (seat) {
      addCardToPlayer(seat, newCard);
      showPlayerActionIcon(seat, "Hit.png");
      if (data.result) {
        handleEndResult(data.result, seat);
      }  
      else {
        setTimeout(showDecisionMessage, 500);
        }
      }
    });
  });

  btnDouble.addEventListener("click", async () => {
    const seat = getPlayerSeatNumber(currentPlayerName);
    showDealingMessage();
    const response = await fetch("/double", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: currentPlayerName })
    });
    
    const data = await response.json();
    const newCard = data.hand[data.hand.length - 1];
    if (seat) addCardToPlayer(seat, newCard);
    setTimeout(showDecisionMessage, 500);
    if (seat) {
      addCardToPlayer(seat, newCard);
      showPlayerActionIcon(seat, "2X.png");
      if (data.result) {
        handleEndResult(data.result, seat);
      } 
      else {
        setTimeout(showDecisionMessage, 500);
      }
    }
  });

  btnSurrender.addEventListener("click", async () => {
    const seat = getPlayerSeatNumber(currentPlayerName);
    showDealingMessage();
    showPlayerActionIcon(seat, "Surrender.png");
    await fetch("/surrender", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: currentPlayerName })
    });

    const response = await fetch("/dealer_turn", { method: "POST" });
    const data = await response.json();
    for (const card of data.dealer) {
      addCardToDealer(card);
      await new Promise(resolve => setTimeout(resolve, 500));
    }
    const resultBox = document.getElementById("result_message");
    resultBox.classList.remove("hidden", "win", "lose");
    if (Array.isArray(data.results)) {
      data.results.forEach((result, i) => {
        setTimeout(() => {
          handleEndResult(result, seat);
        }, i * 1000); 
      });
    } 
    else {
      handleEndResult(data.result, seat);
    }
  });
  
  btnSplit.addEventListener("click", async () => {
    showDealingMessage();
      const response = await fetch("/split_hand", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: currentPlayerName })
    });

    const data = await response.json();
    if (data.success && data.hands) {
      const seat = getPlayerSeatNumber(currentPlayerName);
      if (seat) {
        clearPlayerHand(seat);
        data.hands.forEach(handData => {
          handData.cards.forEach(card => {
          addCardToPlayer(seat, card);
          showPlayerActionIcon(seat, "Split.png");
          });
        });
      setTimeout(showDecisionMessage, 500);
      }
    }
  });

  btnStand.addEventListener("click", async () => {
    const seat = getPlayerSeatNumber(currentPlayerName);
    showDealingMessage();
    const response = await fetch("/dealer_turn", { method: "POST" });
    const data = await response.json();
    showPlayerActionIcon(seat, "Stand.png");
    for (const card of data.dealer) {
      addCardToDealer(card);
      await new Promise(resolve => setTimeout(resolve, 500));
    }
    const resultBox = document.getElementById("result_message");
    resultBox.classList.remove("hidden", "win", "lose");
    if (Array.isArray(data.results)) {
      data.results.forEach((result, i) => {
        setTimeout(() => {
          handleEndResult(result, seat);
        }, i * 1000); 
      });
    } 
    else {
      handleEndResult(data.result, seat);
    }
  });
});

function showDealingMessage() {
  const message = document.getElementById("message");
  message.textContent = "DEALING";
  message.classList.remove("decision", "accepted", "closed");
  message.classList.add("dealing");
}

function showDecisionMessage() {
  const message = document.getElementById("message");
  message.textContent = "MAKE YOUR DECISION";
  message.classList.remove("dealing", "closed", "accepted");
  message.classList.add("decision");
}

function updatePlayerTotal(score, seat) {
  const el = document.getElementById(`player_total_${seat}`);
  if (score > 21) {
    el.textContent = `BUST (${score})`;
    el.classList.add("bust");
  } else {
    el.textContent = score;
    el.classList.remove("bust");
  }
}

function convertCardFormat(card) {
  const [value, suit] = card.split(' of ');
  const suitInitials = { spades: 'S', hearts: 'H', diamonds: 'D', clubs: 'C' };
  return `${value}${suitInitials[suit]}`;
}

function getSelectedChipValue() {
  const chip = document.querySelector(".chip.selected");
  return chip ? parseInt(chip.dataset.value) : 0;
}

function showPlayerActionIcon(seat, iconFileName) {
  const label = document.querySelector(`.player_name_label[data-player="${seat}"]`);
  if (!label) return;

  const icon = label.querySelector(".player_action_icon");
  if (icon) {
    icon.src = iconFileName;
    icon.style.display = "inline-block";
  }
}

function isBlackjack(cards) {
  const values = cards.map(c => {
    const v = c[0];
    if (v === 'A') return 11;
    if (['K', 'Q', 'J', 'T'].includes(v)) return 10;
    return parseInt(v);
  });
  const sum = values.reduce((a, b) => a + b, 0);
  return sum === 21;
}

function handleEndResult(result, seat) {
  const resultBox = document.getElementById("result_message");
  resultBox.classList.remove("hidden", "win", "lose");

  if (result === "win") {
    resultBox.textContent = "YOU WIN!";
    resultBox.classList.add("win");
    playSound("sound_win");
    showPlayerActionIcon(seat, "Win.png");
  } else if (result === "lose") {
    resultBox.textContent = "DEALER WINS!";
    resultBox.classList.add("lose");
    showPlayerActionIcon(seat, "Too many.png");
  } else if (result === "bust") {
    const msg = document.getElementById("message");
    msg.textContent = "PLAYER BUSTS!";
    msg.classList.remove("decision");
    msg.classList.add("dealing");
    showPlayerActionIcon(seat, "Too many.png");
  } else {
    resultBox.textContent = "PUSH!";
    showPlayerActionIcon(seat, "Push.png");
  }

  document.getElementById("action_UI").classList.add("hidden");
}

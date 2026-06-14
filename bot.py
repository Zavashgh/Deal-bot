import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from scraper import scrape_listings
from analyzer import analyze_deals
load_dotenv()

class DealBot:
    SUBSCRIBED_USERS_FILE = 'subscribers.txt'

    def __init__(self):
        self.subscribers = self.load_subscribers()
        self.current_listings = []
        self.watchlist = {}
        self.token = os.environ.get('TELEGRAM_TOKEN')

    def load_subscribers(self):
        subscribers = set()
        if os.path.exists(self.SUBSCRIBED_USERS_FILE):
            with open(self.SUBSCRIBED_USERS_FILE, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line:
                        subscribers.add(int(line))
            print(f"Loaded {len(subscribers)} users from storage: {subscribers}")
        else:
            print("No subscriber file found. Starting fresh.")
        return subscribers

    def save_subscriber(self, chat_id):
        if chat_id not in self.subscribers:
            self.subscribers.add(chat_id)
            with open(self.SUBSCRIBED_USERS_FILE, 'a') as f:
                f.write(f"{chat_id}\n")
            print(f"Permanently saved new user {chat_id} to disk.")

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = update.message.chat_id
        self.save_subscriber(chat_id)
        await update.message.reply_text('Hello! I am your deal-hunting bot. I will ping you whenever new tech listings appear.')

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        chat_id = update.message.chat_id
        self.save_subscriber(chat_id)
        await update.message.reply_text("Checking current live deals, please wait...")

        listings = scrape_listings('https://www.kijiji.ca/b-buy-sell/sherbrooke-qc/c10l1700156')

        if not listings:
            await update.message.reply_text("No recent deals found.")
            return

        self.current_listings = listings
        report = analyze_deals(listings)
        await update.message.reply_text(report, parse_mode='Markdown')
        
    async def watch(self, update, context):
        chat_id = update.message.chat_id
        self.save_subscriber(chat_id)
        
        if not context.args:
            await update.message.reply_text("Usage: /watch GPU\nI'll notify you when that item appears.")
            return
    
        keyword = ''.join(context.args).lower()
        
        if chat_id not in self.watchlist:
            self.watchlist[chat_id] = []
        
        if keyword not in  self.watchlist[chat_id]:
            self.watchlist[chat_id].append(keyword)
            await update.message.reply_text(f"Done! Watching '{keyword}'.")
        else:
            await update.message.reply_text(f"You're already watching '{keyword}'.")       
            

    async def scheduled_deal_job(self, context: ContextTypes.DEFAULT_TYPE):
        if not self.subscribers:
            return

        print("Running scheduled deal check...")
        listings = scrape_listings('https://www.kijiji.ca/b-buy-sell/sherbrooke-qc/c10l1700156')

        if not listings:
            print("Skipping broadcast: No new items found.")
            return[]

        self.current_listings = listings
        report = analyze_deals(listings)

        for chat_id in list(self.subscribers):
            try:
                await context.bot.send_message(chat_id=chat_id, text=report, parse_mode='Markdown')
            except Exception as e:
                print(f"Could not send to subscriber {chat_id}: {e}")

    def run(self):
        app = ApplicationBuilder().token(self.token).build()
        app.job_queue.run_repeating(self.scheduled_deal_job, interval=3600, first=10)
        app.add_handler(CommandHandler('start', self.start))
        app.add_handler(MessageHandler(filters.TEXT, self.handle_message))

        print('Bot is running and listening for new events...')
        app.run_polling()


if __name__ == '__main__':
    bot = DealBot()
    bot.run()
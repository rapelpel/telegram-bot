# bot.py - Ubot (User Bot) Versi Rombakan
import asyncio
import logging
from pyrogram import Client, filters
from pyrogram.types import Message
import config
import json
import os
import re

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

# File untuk simpan allowed groups
GROUPS_FILE = "allowed_groups.json"

class BTDeleterBot:
    def __init__(self):
        self.client = Client(
            name=config.SESSION_NAME,
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN
        )
        self.auto_delete_active = False
        self.allowed_groups = self.load_allowed_groups()
        self.setup_handler()
    
    def load_allowed_groups(self):
        """Load allowed groups dari file"""
        if os.path.exists(GROUPS_FILE):
            try:
                with open(GROUPS_FILE, 'r') as f:
                    return set(json.load(f))
            except:
                return set()
        return set()
    
    def save_allowed_groups(self):
        """Simpan allowed groups ke file"""
        with open(GROUPS_FILE, 'w') as f:
            json.dump(list(self.allowed_groups), f)
    
    def setup_handler(self):
        @self.client.on_message(filters.group)
        async def monitor_group(client: Client, message: Message):
            try:
                if not self.auto_delete_active:
                    return
                
                chat_id = message.chat.id
                
                # Cek apakah grup diizinkan (berdasarkan ID)
                if self.allowed_groups and chat_id not in self.allowed_groups:
                    return
                
                if not message.from_user:
                    return
                
                user_id = message.from_user.id
                
                # Cek member status
                member = await client.get_chat_member(chat_id, user_id)
                
                # Cek apakah title adalah "bt"
                if member.custom_title:
                    title_clean = member.custom_title.lower().strip()
                    if title_clean == config.TARGET_TITLE.lower().strip():
                        logger.info(f"🎯 Menghapus pesan dari {message.from_user.first_name}")
                        
                        await asyncio.sleep(config.DELETE_DELAY)
                        
                        try:
                            await message.delete()
                            logger.info(f"✅ Message {message.id} deleted")
                        except Exception as e:
                            logger.error(f"❌ Gagal: {e}")
            
            except Exception as e:
                logger.error(f"⚠️ Error: {e}")
    
    async def start(self):
        """Start Bot"""
        try:
            await self.client.start()
            
            me = await self.client.get_me()
            print("\n" + "="*60)
            print(f"✅ BOT BERHASIL LOGIN")
            print(f"🤖 Bot: {me.first_name} (@{me.username})")
            print(f"🆔 Bot ID: {me.id}")
            print("="*60)
            print(f"\n🎯 TARGET TITLE: '{config.TARGET_TITLE}'")
            print(f"⏱️  DELETE DELAY: {config.DELETE_DELAY}s")
            print(f"👤 OWNER ID: {config.OWNER_ID}")
            print(f"📋 ALLOWED GROUPS: {list(self.allowed_groups) if self.allowed_groups else 'KOSONG'}")
            print("\n📝 COMMAND DI CHAT PRIBADI (OWNER ONLY):")
            print("  • /start - Toggle Auto Delete ON/OFF")
            print("  • /status - Cek status auto delete")
            print("  • /groups - List semua grup yang diizinkan")
            print("  • /add_group <ID> - Tambah grup by ID")
            print("  • /add_group <LINK> - Tambah grup by private link")
            print("  • /remove_group <ID> - Hapus grup dari whitelist")
            print("\n" + "="*60 + "\n")
            
            # Handle /start command - HANYA DI PRIVATE CHAT & OWNER ONLY
            @self.client.on_message(filters.private & filters.command("start"))
            async def cmd_start(client: Client, message: Message):
                if message.from_user.id != config.OWNER_ID:
                    await message.reply_text("❌ Anda tidak memiliki akses!")
                    return
                
                self.auto_delete_active = not self.auto_delete_active
                
                if self.auto_delete_active:
                    text = "✅ AUTO DELETE AKTIF\n\n📋 Monitoring admin dengan title 'bt'..."
                    logger.info("🟢 AUTO DELETE DIAKTIFKAN")
                else:
                    text = "❌ AUTO DELETE NONAKTIF"
                    logger.info("🔴 AUTO DELETE DINONAKTIFKAN")
                
                await message.reply_text(text)
            
            # Handle /status command - HANYA DI PRIVATE CHAT & OWNER ONLY
            @self.client.on_message(filters.private & filters.command("status"))
            async def cmd_status(client: Client, message: Message):
                if message.from_user.id != config.OWNER_ID:
                    await message.reply_text("❌ Anda tidak memiliki akses!")
                    return
                
                status = "✅ AKTIF" if self.auto_delete_active else "❌ NONAKTIF"
                await message.reply_text(f"Status Auto Delete BT: {status}")
            
            # Handle /groups command - HANYA DI PRIVATE CHAT & OWNER ONLY
            @self.client.on_message(filters.private & filters.command("groups"))
            async def cmd_groups(client: Client, message: Message):
                if message.from_user.id != config.OWNER_ID:
                    await message.reply_text("❌ Anda tidak memiliki akses!")
                    return
                
                if not self.allowed_groups:
                    await message.reply_text("📋 Belum ada grup yang diizinkan\n\nGunakan /add_group <ID/LINK> untuk menambah")
                else:
                    groups_list = "\n".join([f"• {gid}" for gid in sorted(self.allowed_groups)])
                    await message.reply_text(f"📋 GRUP YANG DIIZINKAN:\n\n{groups_list}")
            
            # Handle /add_group command - HANYA DI PRIVATE CHAT & OWNER ONLY
            @self.client.on_message(filters.private & filters.command("add_group"))
            async def cmd_add_group(client: Client, message: Message):
                if message.from_user.id != config.OWNER_ID:
                    await message.reply_text("❌ Anda tidak memiliki akses!")
                    return
                
                try:
                    # Ambil parameter (ID atau link)
                    param = message.text.split(" ", 1)[1].strip()
                    
                    if not param:
                        await message.reply_text("❌ Format: /add_group <ID> atau /add_group <LINK>")
                        return
                    
                    group_id = None
                    
                    # Cek apakah input adalah angka (ID)
                    if param.lstrip('-').isdigit():
                        group_id = int(param)
                    
                    # Cek apakah input adalah link
                    elif "t.me" in param or "telegram.me" in param:
                        # Extract ID dari link: t.me/joinchat/... atau t.me/c/...
                        if "/c/" in param:
                            # Format: t.me/c/123456789
                            match = re.search(r'/c/(\d+)', param)
                            if match:
                                group_id = -100 - int(match.group(1)) if int(match.group(1)) > 100 else -int(match.group(1))
                                group_id = -100 * 1000000 + int(match.group(1)) if int(match.group(1)) < 1000000000 else -100 * 1000000000 - int(match.group(1))
                                # Simplified: just use the number with -100 prefix
                                group_id = int("-100" + match.group(1))
                        elif "/joinchat/" in param:
                            await message.reply_text("⚠️ Link joinchat tidak bisa digunakan. Gunakan link private group: t.me/c/...")
                            return
                    
                    if group_id is None:
                        await message.reply_text("❌ Format ID tidak valid. Gunakan ID (contoh: -1001234567890) atau link (contoh: t.me/c/1234567890)")
                        return
                    
                    if group_id in self.allowed_groups:
                        await message.reply_text(f"⚠️ Grup {group_id} sudah ada di whitelist")
                        return
                    
                    self.allowed_groups.add(group_id)
                    self.save_allowed_groups()
                    
                    await message.reply_text(f"✅ Grup {group_id} ditambahkan!\n\nTotal grup: {len(self.allowed_groups)}")
                    logger.info(f"✅ Grup {group_id} ditambahkan")
                
                except (IndexError, ValueError) as e:
                    await message.reply_text("❌ Format tidak valid. Gunakan: /add_group <ID> atau /add_group <LINK>")
            
            # Handle /remove_group command
            @self.client.on_message(filters.private & filters.command("remove_group"))
            async def cmd_remove_group(client: Client, message: Message):
                if message.from_user.id != config.OWNER_ID:
                    await message.reply_text("❌ Anda tidak memiliki akses!")
                    return
                
                try:
                    # Ambil ID
                    param = message.text.split(" ", 1)[1].strip()
                    
                    if not param:
                        await message.reply_text("❌ Format: /remove_group <ID>")
                        return
                    
                    group_id = int(param)
                    
                    if group_id not in self.allowed_groups:
                        await message.reply_text(f"⚠️ Grup {group_id} tidak ditemukan")
                        return
                    
                    self.allowed_groups.discard(group_id)
                    self.save_allowed_groups()
                    
                    await message.reply_text(f"✅ Grup {group_id} dihapus!\n\nTotal grup: {len(self.allowed_groups)}")
                    logger.info(f"✅ Grup {group_id} dihapus")
                
                except (IndexError, ValueError):
                    await message.reply_text("❌ Format: /remove_group <ID>")
            
            await asyncio.Event().wait()
            
        except Exception as e:
            logger.error(f"💥 Fatal error: {e}")
            print(f"\n❌ ERROR: {e}")
        finally:
            try:
                await self.client.stop()
            except:
                pass

async def main():
    print("\n" + "="*60)
    print("🤖 BOT AUTO DELETE - BT ADMIN")
    print("="*60)
    
    bot = BTDeleterBot()
    await bot.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Bot dihentikan")
import asyncio
from playwright.async_api import async_playwright
import re
import time

async def check_token_balances():
    """
    Main function to check token balances for a list of addresses
    """
    
    try:
        with open('address.txt', 'r', encoding='utf-8') as file:
            addresses = file.readlines()
    except FileNotFoundError:
        print("File address.txt not found!")
        return
    
    unique_addresses = []
    seen_addresses = set()
    
    for line in addresses:
        address = line.strip()
        
        if not address:
            continue
        
        if '→' in address:
            address = address.split('→')[1].strip()
        
        address_lower = address.lower()
        
        if address_lower not in seen_addresses:
            seen_addresses.add(address_lower)
            unique_addresses.append(address)
    
    results_file = open('results.txt', 'w', encoding='utf-8')
    
    original_count = len([line for line in addresses if line.strip()])
    unique_count = len(unique_addresses)
    duplicates_count = original_count - unique_count
    
    info_message = f"Addresses found: {original_count}, unique: {unique_count}"
    if duplicates_count > 0:
        info_message += f", duplicates removed: {duplicates_count}"
    
    print(info_message)
    results_file.write(info_message + '\n')
    results_file.flush()
    
    total_tokens_count = 0
    tokens_summary = {}  
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()
        
        try:
            for address in unique_addresses:
                
                message = f"\n--- Checking address: {address} ---"
                print(message)
                results_file.write(message + '\n')
                results_file.flush()
                
                url = f"https://zkscan.io/explorer/accounts/{address}"
                
                try:
                    await page.goto(url, wait_until='networkidle')
                    
                    await page.wait_for_timeout(2000)
                    
                    try:
                        balance_header_count = await page.locator('h4:has-text("Account Balances")').count()
                        
                        if balance_header_count == 0:
                            message = "Account Balances section not found - account might be empty."
                            print(message)
                            results_file.write(message + '\n')
                            results_file.flush()
                            continue
                        
                        balance_table_count = await page.locator('h4:has-text("Account Balances") + div table.b-table').count()
                        
                        if balance_table_count == 0:
                            message = "Tokens not found or balance is empty."
                            print(message)
                            results_file.write(message + '\n')
                            results_file.flush()
                            continue
                        
                        token_rows = await page.locator('h4:has-text("Account Balances") + div table.b-table tbody tr').all()
                        
                        tokens_found = False
                        
                        if len(token_rows) == 0:
                            message = "Tokens not found or balance is empty."
                            print(message)
                            results_file.write(message + '\n')
                            results_file.flush()
                            continue
                        
                        for row in token_rows:
                            try:
                                cells = await row.locator('td').all()
                                
                                if len(cells) >= 2:
                                    token_name = (await cells[0].text_content()).strip()
                                    amount = (await cells[1].text_content()).strip()
                                    
                                    if token_name and amount:
                                        # Check if this is an NFT (token name starts with "NFT-")
                                        if token_name.startswith("NFT-"):
                                            message = f"Token: {token_name}, Amount: 1 (NFT)"
                                            print(message)
                                            results_file.write(message + '\n')
                                            results_file.flush()
                                            tokens_found = True
                                            
                                            total_tokens_count += 1
                                            
                                            if token_name in tokens_summary:
                                                tokens_summary[token_name] += 1
                                            else:
                                                tokens_summary[token_name] = 1
                                        else:
                                            # For regular tokens, try to parse the amount
                                            try:
                                                amount_value = float(amount.replace(',', ''))
                                                if amount_value > 0:
                                                    message = f"Token: {token_name}, Amount: {amount}"
                                                    print(message)
                                                    results_file.write(message + '\n')
                                                    results_file.flush()
                                                    tokens_found = True
                                                    
                                                    total_tokens_count += 1
                                                    
                                                    if token_name in tokens_summary:
                                                        tokens_summary[token_name] += amount_value
                                                    else:
                                                        tokens_summary[token_name] = amount_value
                                                        
                                            except ValueError:
                                                # If can't parse as number, treat as 1 unit
                                                message = f"Token: {token_name}, Amount: 1"
                                                print(message)
                                                results_file.write(message + '\n')
                                                results_file.flush()
                                                tokens_found = True
                                                
                                                total_tokens_count += 1
                                                
                                                if token_name in tokens_summary:
                                                    tokens_summary[token_name] += 1
                                                else:
                                                    tokens_summary[token_name] = 1
                            
                            except Exception as row_error:
                                print(f"Error processing row: {row_error}")
                                continue
                        
                        if not tokens_found:
                            message = "Tokens not found or balance is empty."
                            print(message)
                            results_file.write(message + '\n')
                            results_file.flush()
                    
                    except Exception as e:
                        try:
                            page_content = await page.content()
                            if 'Account Balances' not in page_content:
                                message = "Tokens not found or balance is empty."
                                print(message)
                                results_file.write(message + '\n')
                                results_file.flush()
                            else:
                                message = f"Error searching for tokens: {e}"
                                print(message)
                                results_file.write(message + '\n')
                                results_file.flush()
                        except:
                            message = "Tokens not found or balance is empty."
                            print(message)
                            results_file.write(message + '\n')
                            results_file.flush()
                
                except Exception as e:
                    message = f"Error loading page: {e}"
                    print(message)
                    results_file.write(message + '\n')
                    results_file.flush()
                
                await page.wait_for_timeout(1000)
        
        finally:
            await browser.close()
            
            results_file.write("\n" + "="*50 + "\n")
            results_file.write("FINAL STATISTICS\n")
            results_file.write("="*50 + "\n")
            
            summary_message = f"Total tokens found: {total_tokens_count}\n"
            print(summary_message)
            results_file.write(summary_message)
            
            if tokens_summary:
                results_file.write("\nTotal tokens by type:\n")
                print("\nTotal tokens by type:")
                for token_name, total_amount in sorted(tokens_summary.items()):
                    if total_amount == int(total_amount):
                        formatted_amount = str(int(total_amount))
                    else:
                        formatted_amount = f"{total_amount:.10f}".rstrip('0').rstrip('.')
                    
                    token_stat = f"{token_name}: {formatted_amount} total"
                    print(token_stat)
                    results_file.write(token_stat + "\n")
            else:
                no_tokens_message = "No tokens found in any account."
                print(no_tokens_message)
                results_file.write(no_tokens_message + "\n")
            
            results_file.close()

def main():
   
    print("Starting token balance check...")
    asyncio.run(check_token_balances())
    print("\nCheck completed!")

if __name__ == "__main__":
    main()
import csv, random, os, time

TEMPLATES = {
    "Billing": [
        "I was charged twice for my subscription.",
        "Refund still not received since last week.",
        "Why did my price increase this cycle?",
        "Invoice is missing for last month."
    ],
    "Technical Issue": [
        "App crashes on startup after update.",
        "Error 500 when I try to upload a file.",
        "Live chat refuses to connect.",
        "Export to CSV freezes at 90%."
    ],
    "Account Management": [
        "How can I change my account email?",
        "Need to update my billing address.",
        "Please delete my account permanently.",
        "How to transfer workspace ownership?"
    ],
    "Feedback": [
        "Please add keyboard shortcuts to the editor.",
        "Loving the new UI—keep it up!",
        "Dark mode is great; add scheduling next.",
        "More analytics would be very helpful."
    ],
    "Other": [
        "What are your business hours?",
        "Do you have an API rate limit?",
        "Is there a student discount?",
        "Where can I find your privacy policy?"
    ]
}

def main(n=500, out_dir="data/new"):
    os.makedirs(out_dir, exist_ok=True)
    ts = int(time.time())
    fp = os.path.join(out_dir, f"new_data_{ts}.csv")
    with open(fp, "w", encoding="utf-8", newline="") as f:
        fieldnames = ["text", "label", "username", "brand"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for i in range(n):
            label = random.choice(list(TEMPLATES))
            text = random.choice(TEMPLATES[label])
            writer.writerow({
                "text": text,
                "label": label if random.random() > 0.15 else "",
                "username": f"@user{i}",
                "brand": "Acme"
            })
    print(f"Wrote {n} rows to {fp}")

if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
Demo: Tweet duygu analizi - hisse bazli.
Kullanim: python analyze_tweets.py
"""
from hisse_bazli_analiz import analyze_tweet_by_ticker

if __name__ == "__main__":
    print("=" * 60)
    print("TWEET DUYGU ANALIZI - HISSE BAZLI DEMO")
    print("=" * 60)

    tweet = "Soros Fund bought $MSFT +161k shares, sold $SNOW"

    print(f"\nTweet: {tweet}\n")
    results = analyze_tweet_by_ticker(tweet)

    for ticker, analiz in results.items():
        print(f"  {ticker}: {analiz['sinif'].upper()} (%{analiz['guven']})")
        print(f"    Cumle: {analiz['cumle']}")
        print(f"    Yontem: {analiz['yontem']} | Dil: {analiz['dil']} | Model: {analiz['model']}")
        print()

    print("=" * 60)

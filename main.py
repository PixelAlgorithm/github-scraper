import requests
from bs4 import BeautifulSoup
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import re

def scrape_github_trending():
    url='https://github.com/trending'
    print("Fetching content from GitHub Trending...")
    response=requests.get(url)
    if response.status_code!=200:
        print(f"Failed to load page. Status code: {response.status_code}")
        return []
    soup=BeautifulSoup(response.content,'html.parser')
    repos=soup.find_all('article',class_='Box-row')
    repo_data=[]
    for repo in repos:
        repo_name_tag=repo.find('h2',class_='h3')
        repo_name=repo_name_tag.a.text.replace('\n','').replace(' ','')
        description_tag=repo.find('p',class_='col-9')
        description=description_tag.text.strip() if description_tag else 'No description'
        lang_tag=repo.find('span',itemprop='programmingLanguage')
        language=lang_tag.text.strip() if lang_tag else 'Not specified'

        star_tag=repo.select_one('a[href$="/stargazers"]')
        
        stars=star_tag.text.strip() if star_tag else '0'
        repo_data.append({'RepoName':repo_name,'Description':description,'Language':language,'Stars':stars})
    print(f"Data Scraped {len(repo_data)} repositories successfully.")
    return repo_data

def clean_and_analyze(data):
    df=pd.DataFrame(data)
    print("Cleaning and preprocessing data...")
    def convert_stars_to_int(star_str):
        star_str=star_str.replace(',','')
        if 'k' in star_str:
            return int(float(star_str.replace('k',''))*1000)
        return int(star_str)
    df['Stars']=df['Stars'].apply(convert_stars_to_int)
    print("Data cleaned")
    df.to_csv('github_trending_repos.csv',index=False)
    print("Cleaned data saved as 'github_trending_repos.csv'.")
    print("\n--- Descriptive Statistics for Stars---")
    print(df[['Stars']].describe())
    lang_dist=df['Language'].value_counts()
    print("\n--- Distribution of Repositories by Language ---")
    print(lang_dist)
    print("\nGenerating visualizations...")
    sns.set_theme(style="whitegrid")
    top_langs=lang_dist[lang_dist.index!='Not specified'].head(10)
    plt.figure(figsize=(12,8))
    sns.barplot(x=top_langs.values,y=top_langs.index,hue=top_langs.index,palette='cubehelix',legend=False)
    plt.title('Top 10 Languages on GitHub Trending')
    plt.xlabel('Number of Repositories')
    plt.ylabel('Programming Language')
    plt.tight_layout()
    plt.savefig('language_distribution_barchart.png')
    print("Saved as language_distribution_barchart.png")
    df_plot_stars=df[df['Language'].isin(top_langs.index)]
    plt.figure(figsize=(14,8))
    sns.boxplot(x='Language',y='Stars',data=df_plot_stars,palette='rocket')
    plt.title('Distribution of Stars by Programming Language')
    plt.xlabel('Programming Language')
    plt.ylabel('Number of Stars')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('stars_vs_language_boxplot.png')
    print("Saved as stars_vs_language_boxplot.png")

if __name__=='__main__':
    scraped_data=scrape_github_trending()
    if scraped_data:
        clean_and_analyze(scraped_data)
        print("Finished!")
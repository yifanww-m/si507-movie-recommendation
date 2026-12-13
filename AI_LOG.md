# AI Usage Log

## Session 1

**Date:** October 15, 2026
**AI Tool:** ChatGPT

### What I Asked
I used ChatGPT to brainstorm potential topics for my SI 507 capstone project and explore possible data structures and algorithms. We discussed different project ideas, including a movie recommendation system and a recipe finder, and considered their potential data sources.

### What I Kept, What I Changed, and Why
I decided to focus on two project ideas that interested me and seemed feasible to implement. I considered using dictionaries for organizing movie data and sets for comparing recipe ingredients. I also refined the project scope to keep both ideas manageable and suitable for the course requirements.

## Session 2

**Date:** December 13, 2026
**AI Tool:** ChatGPT (Codex)

### What I Asked

I asked ChatGPT to help complete the SI 507 capstone from the proposal and the final-deliverables instructions. ChatGPT implemented the MovieLens loader, genre index, ranking queries, Streamlit interface, and pytest tests. It also drafted the specification, setup instructions, and recording outline.

### What Was Kept, What Changed, and Why

The proposal's MovieLens data source, genre dictionary, and average-rating sort were kept. The implementation added a minimum rating count so a viewer can exclude films with very few ratings. It uses rating count and movie ID to break exact score ties consistently. A genre comparison and a title search were added alongside recommendations to give viewers two more ways to explore the same data. The specification records the full-scan alternative and the added filtering and sorting rules. The ranking test uses a small, deliberately shuffled fixture so a correct result can be checked by hand.

from django.shortcuts import render, redirect
from django.contrib import messages
import random
import markdown2
from . import util

def index(request):
    return render(request, "encyclopedia/index.html", {
        "entries": util.list_entries()
    })

def entry(request, title):
    content = util.get_entry(title)
    if content is None:
        return render(request, "encyclopedia/error.html", {
            "message": f"The page '{title}' was not found."
        }, status=404)
    # Convert Markdown to HTML so links like [Python](/wiki/Python) render as clickable links
    html_content = markdown2.markdown(content)
    return render(request, "encyclopedia/entry.html", {
        "title": title,
        "content": html_content
    })

def search(request):
    query = request.GET.get('q', '').strip()
    if not query:
        return redirect('encyclopedia:index')
    
    entries = util.list_entries()
    # Exact match
    if any(e.lower() == query.lower() for e in entries):
        return redirect('encyclopedia:entry', title=query)
    
    # Search for substring matches
    results = [e for e in entries if query.lower() in e.lower()]
    return render(request, "encyclopedia/search.html", {
        "query": query,
        "results": results
    })

def new(request):
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        content = request.POST.get('content', '').strip()
        if not title:
            messages.error(request, 'Title cannot be empty.')
            return render(request, 'encyclopedia/new.html')
        
        # Check if title exists (case-insensitive)
        entries = util.list_entries()
        if any(e.lower() == title.lower() for e in entries):
            messages.error(request, 'An entry with this title already exists.')
            return render(request, 'encyclopedia/new.html', {
                'title': title,
                'content': content
            })
        
        # convert shorthand links like [Python] into explicit wiki links when possible
        content_to_save = util.autolink_content(content)
        util.save_entry(title, content_to_save)
        return redirect('encyclopedia:entry', title=title)
    
    return render(request, 'encyclopedia/new.html')




def edit(request, title):
    entry_content = util.get_entry(title)
    if entry_content is None:
        return render(request, 'encyclopedia/error.html', {
            'message': f'The page "{title}" was not found.'
        }, status=404)
    
    if request.method == 'POST':
        new_content = request.POST.get('content', '').strip()
        # convert shorthand links when saving edits
        content_to_save = util.autolink_content(new_content)
        util.save_entry(title, content_to_save)
        return redirect('encyclopedia:entry', title=title)
    
    return render(request, 'encyclopedia/edit.html', {
        'title': title,
        'content': entry_content
    })

def random_page(request):
    entries = util.list_entries()
    if not entries:
        return render(request, 'encyclopedia/error.html', {
            'message': 'No entries available.'
        })
    choice = random.choice(entries)
    return redirect('encyclopedia:entry', title=choice)
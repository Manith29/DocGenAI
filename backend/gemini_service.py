import google.generativeai as genai
import os

genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

def generate_content(prompt, context="", max_words=None):
    try:
        # Use the latest stable Gemini model
        model = genai.GenerativeModel('models/gemini-2.0-flash')
        
        # Add word limit guidance if specified (not a hard limit)
        if max_words:
            prompt = f"{prompt}\n\nLength guidance: Aim for around {max_words} words. Complete all thoughts - it's better to exceed slightly than to end abruptly."
        
        full_prompt = f"{context}\n\n{prompt}" if context else prompt
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        print(f"Error generating content: {e}")
        return None

def generate_outline(topic, doc_type, num_items=5):
    if doc_type == 'docx':
        prompt = f"""Generate an outline for a professional document about "{topic}".
Provide exactly {num_items} main section headings.
Format: Return only the section titles, one per line, without numbering or extra formatting."""
    else:
        prompt = f"""Generate slide titles for a PowerPoint presentation about "{topic}".
Provide exactly {num_items} slide titles.
Format: Return only the slide titles, one per line, without numbering or extra formatting."""
    
    try:
        result = generate_content(prompt)
        if result:
            sections = [line.strip() for line in result.strip().split('\n') if line.strip()]
            return sections[:num_items]
        return None
    except Exception as e:
        print(f"Error generating outline: {e}")
        return None

def generate_section_content(section_title, project_topic, doc_type, all_sections, current_index, max_words=None):
    """Generate content for a specific section with full project context."""
    
    # Build context from all sections
    outline_context = "\n".join([f"{i+1}. {s['title']}" for i, s in enumerate(all_sections)])
    
    # Get previous section content for continuity
    previous_context = ""
    if current_index > 0 and all_sections[current_index - 1].get('content'):
        prev_section = all_sections[current_index - 1]
        previous_context = f"\n\nPrevious section '{prev_section['title']}' covered:\n{prev_section['content'][:200]}..."
    
    if doc_type == 'pptx':
        # PowerPoint: Clear, concise bullet points
        prompt = f"""You are creating content for a PowerPoint presentation about "{project_topic}".

Project Outline:
{outline_context}

Current Slide: {current_index + 1}. {section_title}{previous_context}

Create bullet-point content for this slide. Follow these guidelines:
- Write 3-5 clear, impactful bullet points
- Each bullet should be a complete thought (1-2 lines)
- Focus on key insights, not just lists
- Use action-oriented language
- Ensure content flows from previous slides
- DO NOT provide multiple options or alternatives
- DO NOT number the options (like "Option 1", "Option 2")
- Write ONLY the final bullet points

Target length: 60-100 words total. Complete all bullet points properly - no abrupt endings.

Format using dashes (-) for bullets. Provide the content directly without any preamble."""

    else:
        # Word document: Detailed, flowing content
        prompt = f"""You are writing a professional document about "{project_topic}".

Document Outline:
{outline_context}

Current Section: {current_index + 1}. {section_title}{previous_context}

Write comprehensive content for this section. Follow these guidelines:
- Write in a professional, informative tone
- Create well-structured paragraphs with smooth transitions
- Include specific details, examples, or insights
- Ensure logical flow from previous sections
- Make content substantive and valuable
- DO NOT provide multiple options or alternatives
- DO NOT write "Here are some options" or similar phrases
- Write ONE cohesive piece of content

Target length: {max_words if max_words else 200} words. Ensure all paragraphs are complete with proper conclusions."""

    return generate_content(prompt)

def refine_content(original_content, refinement_prompt, doc_type, max_words=None):
    """Refine existing content based on user feedback."""
    
    format_hint = "bullet points using dashes (-)" if doc_type == 'pptx' else "well-structured paragraphs"
    
    prompt = f"""Original content:
{original_content}

User's refinement request: {refinement_prompt}

Please provide the refined version following the user's request. 
- Maintain the same format: {format_hint}
- Make ONE refined version (do not provide multiple options)
- Ensure all content is complete with no abrupt endings
- Keep the professional tone consistent

Provide ONLY the refined content, nothing else."""
    
    return generate_content(prompt, max_words=max_words)

'''
Implementation of skyline silhouette problem using divide and conquer algorithm
         
run in terminal : py skyline_plain.py
result : prints key points of silhouette and saves an SVG drawing as an html file opened in browser

'''

def get_skyline(buildings):
    """
    Args: Buildings list each with coordinates of [left_x, right_x, height]
    
    Returns: a list of key points [[x, height], ...] that traces the skyline silhouette
         (starting at position 'x', skyline height becomes 'height')
    """
    # base caseL no buildings --> empty skyline
    if not buildings:
        return []
    # baes case: one building: skyline is just 2 points: 
        # at 'left', heigh jumps to 'height'
        # at 'right', height drops to 0 (ground)
    if len(buildings) == 1:
        left, right, height = buildings[0]
        return [[left, height], [right, 0]]

    # DIVIDE: split list into 2 halves at midpoint 
    mid = len(buildings) // 2

    # CONQUER + Combine : solve each hallf recurisvely and then merge w/ helper function
    return merge(get_skyline(buildings[:mid]), get_skyline(buildings[mid:]))


def merge(left, right):
    '''
    Combine 2 skylines into one (each skyline is a sorted list of [x, height])
    '''
    i = j = 0 # i = position in left skyline, j = position in right
    h1 = h2 = 0 # h1 current height of left skyline, h2 current height of right
                # initialize to 0 because just ground
    result = [] # initalize merged skyline being built

    def add(x, h):
        '''
        append key point [x, height] to result, unless height changed

        If last point already has height h (EX: 2 touching buildings of same height), 
        then point is redundant (outline will be flat), so ignore
        '''
        if not result or result[-1][1] != h:   # skip redundant heights
            result.append([x, h])

    # go through both skylines while both still have key points left
    while i < len(left) and j < len(right):
        if left[i][0] < right[j][0]:
            # left skyline changes first so take its new height
            x, h1 = left[i]
            i += 1
        elif right[j][0] < left[i][0]:
            # right skyline changes first: take its new height
            x, h2 = right[j]
            j += 1
        else:                                  # both skylines change at same x: advance both
            x, h1 = left[i]
            _, h2 = right[j] # _ is still x
            i += 1
            j += 1
        add(x, max(h1, h2))

    # one skyline done, and the other's remaining points can't be hidden so copy through
    # they still go through add so skip reundant heights stil applies
    for x, h in left[i:]:
        add(x, h)
    for x, h in right[j:]:
        add(x, h)
    return result


def show(buildings, path="compare.svg", width=900, height=400, pad=40):
    """
    Draw the input buildings (blue) and the computed skyline (red) as an SVG
    """
    sky = get_skyline(buildings) # each entry will be a key point [x,h] = at position x, skyline changes at heigth h
    
    # find extent of the entire building scene so drawing is scaled to fit it
    xmin = min(b[0] for b in buildings) # leftmost edge
    xmax = max(b[1] for b in buildings) # rightmost edge
    hmax = max(b[2] for b in buildings) # tallest building
    
    # one scale factor for both axes, determined by whichever widge or height is limited first
    scale = min(width / (xmax - xmin), height / hmax)
    W = (xmax - xmin) * scale + 2 * pad # total image width
    H = hmax * scale + 2 * pad # total image height
    
    # convert building coordinates to pixel coordinates
    X = lambda x: pad + (x - xmin) * scale
    # y=0 is the top, flip so that height 0 is at bottom of map
    Y = lambda h: H - pad - h * scale          # SVG's y axis points down

    
    # initialize SVG file with white background
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}">',
           '<rect width="100%" height="100%" fill="white"/>']
    
    # input: draw each building as translucent blue rectangles
    for l, r, h in buildings:                  
        out.append(f'<rect x="{X(l):.1f}" y="{Y(h):.1f}" width="{(r - l) * scale:.1f}" '
                   f'height="{h * scale:.1f}" fill="steelblue" fill-opacity="0.25" stroke="steelblue"/>')
    
    # start skyline on the ground
    d, prev = f"M {X(sky[0][0]):.1f} {Y(0):.1f}", 0 
    # output: draw skyline as red step line
        # for eack key point, go horizontally to its x at old height, then vertically to the new height
    for x, h in sky:                           
        d += f" L {X(x):.1f} {Y(prev):.1f} L {X(x):.1f} {Y(h):.1f}"
        prev = h
    out.append(f'<path d="{d}" fill="none" stroke="crimson" stroke-width="3"/>')
    out.append("</svg>")
    
    # SVG text to disk
    with open(path, "w") as f:
        f.write("\n".join(out))
    print("Skyline:", sky, "-> saved to", path) # skyline drawing saved in compare.svg file

import random

# generate 10 random building coordinates [left, right, height]
def random_city(n=10, max_x=30, max_w=8, max_h=15):
    '''
    generate n random buildings [left, right, height] for easy testing

    small coordinate range max_x makes building overlap and touch often
    '''
    buildings = []
    for _ in range(n):
        left = random.randint(0, max_x)
        buildings.append([left, left + random.randint(1, max_w), random.randint(1, max_h)])
    return buildings


if __name__ == "__main__":
    # 5 buildings example
    # show([[2, 9, 10], [3, 7, 15], [5, 12, 12], [15, 20, 10], [19, 24, 8]]) # 5 buildings
    # open compare.svg html file saved in same folder
    
    # random city test
    show(random_city(), path="random1.svg")
    # open random1.svg html file in browswer to view

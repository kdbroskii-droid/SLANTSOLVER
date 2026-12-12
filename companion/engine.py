"""Local-first question solving for SlantSolver.Sparx.

The engine deliberately prefers transparent, checkable methods over invented answers.
"""
from __future__ import annotations

import ast
import math
import re
import statistics
import time
from typing import Any

try:
    import sympy as sp
    from sympy.parsing.sympy_parser import (
        parse_expr, standard_transformations, implicit_multiplication_application,
        convert_xor,
    )
    SYMPY_AVAILABLE = True
except Exception:
    SYMPY_AVAILABLE = False

TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)


def result(answer: str, steps: list[str], confidence: str = "Medium", note: str = "Check the working and make sure the question was copied correctly.") -> dict[str, Any]:
    return {"answer": answer, "steps": steps, "confidence": confidence, "note": note}


def _safe_expression(source: str):
    """Parse only numeric arithmetic and the variable x; reject all other names."""
    if not SYMPY_AVAILABLE:
        raise ValueError("The Maths engine is not installed. Run the companion setup again.")
    source = source.replace("×", "*").replace("÷", "/").replace("−", "-").replace("^", "**")
    if not re.fullmatch(r"[0-9xX+*/().,\s%\-]*", source):
        raise ValueError("I can only calculate arithmetic expressions using numbers, x and + − × ÷ brackets or powers.")
    source = source.replace("X", "x").replace("%", "/100")
    x = sp.Symbol("x")
    return parse_expr(source, local_dict={"x": x}, global_dict={
        "Integer": sp.Integer, "Float": sp.Float, "Rational": sp.Rational,
        "Symbol": sp.Symbol, "Add": sp.Add, "Mul": sp.Mul, "Pow": sp.Pow,
    }, transformations=TRANSFORMS, evaluate=True)


def _maths(question: str) -> dict[str, Any]:
    q = question.strip()
    low = q.lower()
    # Mean, median and range from a clearly listed data set.
    data_match = re.search(r"(?:mean|average|median|range)\s+(?:of\s+)?(?:the\s+)?(?:numbers?\s*)?[:=]?\s*([\d.,\s]+)", low)
    if data_match:
        values = [float(v) for v in re.findall(r"\d+(?:\.\d+)?", data_match.group(1))]
        if values:
            if "median" in low:
                answer = statistics.median(values); label = "Median"
                steps = ["Put the values in order: " + ", ".join(map(str, sorted(values))), "There are " + str(len(values)) + " values.", "The middle value" + ("s are averaged." if len(values) % 2 == 0 else " is the median.")]
            elif "range" in low:
                answer = max(values)-min(values); label = "Range"
                steps = ["Largest value = " + str(max(values)), "Smallest value = " + str(min(values)), "Range = largest − smallest."]
            else:
                answer = statistics.mean(values); label = "Mean"
                steps = ["Add the values: " + " + ".join(map(str, values)) + " = " + str(sum(values)), "Divide the total by " + str(len(values)) + ".", "Mean = total ÷ number of values."]
            return result(f"{label} = {answer:g}", steps, "High")

    # Percentage of an amount.
    m = re.search(r"(\d+(?:\.\d+)?)\s*%\s*(?:of)\s*£?([\d,]+(?:\.\d+)?)", low)
    if not m:
        m = re.search(r"(?:what is|find|calculate)\s+(\d+(?:\.\d+)?)\s*percent\s+of\s+£?([\d,]+(?:\.\d+)?)", low)
    if m:
        pct=float(m.group(1)); amount=float(m.group(2).replace(",","")); answer=pct/100*amount
        return result(f"{pct:g}% of {amount:g} = {answer:g}", [f"Convert the percentage to a decimal: {pct:g} ÷ 100 = {pct/100:g}.", f"Multiply by the amount: {pct/100:g} × {amount:g} = {answer:g}."], "High")

    # Percentage increase/decrease.
    m = re.search(r"(increase|decrease|discount|reduc\w*)\D{0,25}(\d+(?:\.\d+)?)\s*%\D{0,20}(?:from|of|on)?\s*£?([\d,]+(?:\.\d+)?)", low)
    if m:
        kind,pct_s,amount_s=m.groups(); pct=float(pct_s); amount=float(amount_s.replace(",",""))
        change=amount*pct/100; answer=amount-change if kind in ("decrease","discount") or kind.startswith("reduc") else amount+change
        return result(f"New amount = {answer:g}", [f"Find {pct:g}% of {amount:g}: {change:g}.", ("Subtract" if answer<amount else "Add") + f" the change {'from' if answer<amount else 'to'} the original amount.", f"{amount:g} {'−' if answer<amount else '+'} {change:g} = {answer:g}."], "High")

    # Ratio sharing: share  x:y in total amount.
    m = re.search(r"share\s+(?:£)?([\d.]+)\s+(?:in\s+the\s+)?ratio\s+(\d+)\s*[:/]\s*(\d+)", low)
    if m:
        total=float(m.group(1)); a=int(m.group(2)); b=int(m.group(3)); unit=total/(a+b)
        return result(f"Shares = {a*unit:g} and {b*unit:g}", [f"Add the ratio parts: {a} + {b} = {a+b}.", f"One part = {total:g} ÷ {a+b} = {unit:g}.", f"First share = {a} × {unit:g} = {a*unit:g}.", f"Second share = {b} × {unit:g} = {b*unit:g}."], "High")

    # Speed, distance and time.
    m = re.search(r"(?:speed|distance|time)\D{0,40}(\d+(?:\.\d+)?)\s*(km/h|km\s*per\s*hour|m/s|mph|miles? per hour|metres? per second|meters? per second|km|miles?|metres?|meters?|hours?|hrs?|minutes?|mins?|seconds?|secs?)", low)
    if m and any(w in low for w in ("speed","distance","time")):
        value=float(m.group(1)); unit=m.group(2)
        if "speed" in low and ("distance" in low or "time" in low):
            nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?", low)]
            if len(nums)>=2:
                d,t=nums[-2:]; ans=d/t
                return result(f"Speed = {ans:g} distance-units per time-unit", [f"Use speed = distance ÷ time.", f"Substitute: {d:g} ÷ {t:g} = {ans:g}.", "Check that the distance and time units are compatible."], "Medium")

    # Area/perimeter of common 2D shapes.
    nums=[float(x) for x in re.findall(r"\d+(?:\.\d+)?", low)]
    if len(nums)>=2 and any(w in low for w in ("rectangle","rectangular")) and ("area" in low or "perimeter" in low):
        a,b=nums[-2:]
        if "area" in low:
            return result(f"Area = {a*b:g} square units", [f"Use area = length × width.", f"{a:g} × {b:g} = {a*b:g}."])
        return result(f"Perimeter = {2*(a+b):g} units", [f"Use perimeter = 2 × (length + width).", f"2 × ({a:g} + {b:g}) = {2*(a+b):g}."])
    if nums and "circle" in low and ("area" in low or "circumference" in low):
        r=nums[-1]
        if "area" in low:
            return result(f"Area = {math.pi*r*r:.4g} square units", ["Use area = πr².", f"Substitute the radius: π × {r:g}².", f"Area ≈ {math.pi*r*r:.4g}."])
        return result(f"Circumference = {2*math.pi*r:.4g} units", ["Use circumference = 2πr.", f"2 × π × {r:g} ≈ {2*math.pi*r:.4g}."])

    # Solve a linear equation in x.
    equation = re.search(r"(?:solve\s*)?(?:for\s+x\s*:?\s*)?([0-9xX+*/().\s^\-]+)\s*=\s*([0-9xX+*/().\s^\-]+)", q)
    if equation and "x" in q.lower():
        left_s,right_s=equation.groups()
        try:
            left=_safe_expression(left_s); right=_safe_expression(right_s)
            x=sp.Symbol("x")
            solutions=sp.solve(sp.Eq(left,right),x)
            if not solutions:
                return result("No solution found.", ["The equation was rearranged and checked for values of x.", "This equation may have no solution."], "Medium")
            if len(solutions)==1:
                value=sp.simplify(solutions[0])
                if value.is_real:
                    steps=[f"Start with: {sp.sstr(left)} = {sp.sstr(right)}.", "Collect the x terms on one side and constants on the other.", f"Solve to get x = {sp.sstr(value)}."]
                    return result(f"x = {sp.sstr(value)}",steps,"High")
            return result("Solutions: "+", ".join("x = "+sp.sstr(v) for v in solutions), ["Solve the equation for x.", "The equation has more than one solution."], "Medium")
        except Exception:
            pass

    # Arithmetic expression if it is not an equation.
    expr=q.replace("What is","").replace("what is","").replace("Calculate","").replace("calculate","").replace("Work out","").replace("work out","").strip(" ?=")
    try:
        parsed=_safe_expression(expr)
        if not parsed.free_symbols:
            value=sp.simplify(parsed)
            return result(f"Answer = {sp.sstr(value)}", [f"Expression: {expr}.", f"Evaluate using the order of operations: {sp.sstr(value)}.", f"Decimal form: {float(value):g}" if value.is_number else "Keep the exact form where possible."], "High")
    except Exception:
        pass

    return result("I could not confidently identify the Maths method.", ["Try entering one clear question at a time.", "For an equation, include the equals sign and use x for the unknown.", "For a word problem, include all numbers and units."], "Low", "This local version supports arithmetic, linear equations, percentages, ratio sharing, basic statistics and selected geometry. It will say when it cannot solve a question.")


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 20]


def _reader(question: str, passage: str) -> dict[str, Any]:
    sentences=_sentences(passage)
    if not sentences:
        return result("The passage does not contain enough readable text.", ["Paste the full passage, including the paragraph that relates to the question."], "Low")
    terms=[w for w in re.findall(r"[a-zA-Z']{3,}", question.lower()) if w not in {"what","when","where","which","would","could","does","this","that","from","with","about","explain","describe","passage","text","give","find","name","tell"}]
    scored=[]
    for sentence in sentences:
        words=set(re.findall(r"[a-zA-Z']{3,}",sentence.lower()))
        score=sum(2 if t in words else 0 for t in terms)
        scored.append((score,sentence))
    scored.sort(key=lambda x:x[0],reverse=True)
    selected=[s for score,s in scored[:3] if score>0]
    if not selected:
        selected=sentences[:2]
    evidence=" ".join(selected)
    steps=["I searched the supplied passage for words and ideas related to the question.", "Relevant evidence: “"+evidence+"”", "Use this evidence to form an answer in your own words; the passage may need more context."]
    return result("Possible evidence from the passage: "+evidence,steps,"Medium","This is an evidence finder, not a full literary interpretation. Check the surrounding paragraph and the exact wording of the question.")


SCIENCE = [
    (("photosynthesis",), "Photosynthesis is the process plants use to make glucose using light energy.", ["Chlorophyll in chloroplasts absorbs light energy.", "Plants take in carbon dioxide from the air and water from the soil.", "Glucose is produced and oxygen is released.", "Word equation: carbon dioxide + water → glucose + oxygen."]),
    (("respiration",), "Respiration releases energy from glucose in cells.", ["In aerobic respiration, glucose reacts with oxygen.", "The products are carbon dioxide and water.", "Word equation: glucose + oxygen → carbon dioxide + water.", "The released energy is used for cell processes."]),
    (("osmosis",), "Osmosis is the net movement of water through a partially permeable membrane from a dilute solution to a more concentrated solution.", ["Water moves down its water-potential gradient.", "The membrane allows water through but restricts some dissolved substances.", "The net movement continues until equilibrium is reached."]),
    (("diffusion",), "Diffusion is the net movement of particles from a region of higher concentration to a region of lower concentration.", ["Particles move randomly in all directions.", "There is an overall movement down the concentration gradient.", "Diffusion does not require energy from respiration."]),
    (("natural selection",), "Natural selection is a process through which inherited characteristics that improve survival and reproduction can become more common over generations.", ["Individuals in a population show variation.", "Some variation is inherited.", "Individuals with advantageous inherited features are more likely to reproduce.", "Those alleles can become more common over generations."]),
    (("atom", "atomic structure"), "An atom has a tiny central nucleus containing protons and usually neutrons, with electrons around the nucleus.", ["Protons have a positive charge.", "Neutrons have no charge.", "Electrons have a negative charge.", "In a neutral atom, the number of protons equals the number of electrons."]),
    (("ionic bonding",), "Ionic bonding is the electrostatic attraction between oppositely charged ions.", ["Electrons are transferred from one atom to another.", "This forms positive and negative ions.", "The oppositely charged ions attract strongly in a giant ionic lattice."]),
    (("covalent bonding",), "Covalent bonding involves a shared pair of electrons between atoms.", ["Atoms share electrons to obtain more stable outer electron arrangements.", "A covalent bond is the attraction between the shared pair and both nuclei."]),
    (("density",), "Density is mass per unit volume.", ["Use density = mass ÷ volume.", "Make sure the units are compatible.", "Common units include kg/m³ and g/cm³."]),
    (("force", "newton"), "A resultant force causes an object to accelerate.", ["Use resultant force = mass × acceleration (F = ma).", "Force is measured in newtons (N).", "Mass is measured in kilograms (kg) and acceleration in m/s²."]),
    (("voltage", "potential difference"), "Potential difference is the energy transferred per unit charge.", ["Use V = E ÷ Q.", "Voltage is measured in volts (V).", "In a series circuit, the potential differences across components add to the supply potential difference."]),
    (("current",), "Electric current is the rate of flow of electric charge.", ["Use current = charge ÷ time (I = Q/t).", "Current is measured in amperes (A).", "In a series circuit, the current is the same at every point."]),
    (("energy",), "Energy is transferred between stores and can be dissipated to the surroundings, often by heating.", ["Energy is conserved: it is not created or destroyed.", "Useful energy transfers increase the intended energy store.", "Some energy is often dissipated to less useful stores."]),
    (("ecosystem",), "An ecosystem is the interaction of a community of organisms with the non-living parts of their environment.", ["Producers transfer energy into food chains, usually using light.", "Consumers obtain energy by feeding on other organisms.", "Decomposers break down dead material and recycle nutrients."]),
]
def _science(question: str) -> dict[str, Any]:
    low=question.lower()
    for keys,answer,steps in SCIENCE:
        if any(k in low for k in keys):
            return result(answer,steps,"Medium","This is a concise local science reference. Check whether your course uses a more specific definition or required wording.")
    return result("I do not have a reliable local reference for that Science topic yet.", ["Try naming the key concept, such as photosynthesis, atoms, forces, electricity or ecosystems.", "Include the exact question and any data or diagram labels.", "I will not guess when the local reference does not cover the topic."], "Low", "The offline Science reference covers selected core topics; unsupported topics need a broader reasoning provider or a trusted textbook.")


def analyse_question(subject: str, question: str, passage: str = "") -> dict[str, Any]:
    started=time.perf_counter()
    if subject=="maths":
        output=_maths(question)
    elif subject=="reader":
        output=_reader(question,passage)
    elif subject=="science":
        output=_science(question)
    else:
        output=result("Unknown subject.",["Choose Maths, Reader or Science."],"Low")
    output["processing_ms"]=round((time.perf_counter()-started)*1000,2)
    return output

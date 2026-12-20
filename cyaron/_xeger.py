"""Generate random strings from regular expressions."""

# Forked from xeger by Colm O'Connor; adapted for cyaron

# Copyright (C) 2015, Colm O'Connor
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#     * Redistributions of source code must retain the above copyright
#       notice, this list of conditions and the following disclaimer.
#     * Redistributions in binary form must reproduce the above copyright
#       notice, this list of conditions and the following disclaimer in the
#       documentation and/or other materials provided with the distribution.
#     * Neither the name of the Leapfrog Direct Response, LLC, including
#       its subsidiaries and affiliates nor the names of its
#       contributors, may be used to endorse or promote products derived
#       from this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED
# TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR
# PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL LEAPFROG DIRECT RESPONSE, LLC,
# INCLUDING ITS SUBSIDIARIES AND AFFILIATES, BE LIABLE FOR ANY DIRECT,
# INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
# (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
# SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT
# LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY
# OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH
# DAMAGE.

import itertools
import string
from random import Random

try:
    from re import _parser as sre_parse
except ImportError:
    import sre_parse


class Xeger:
    def __init__(self, limit=10, seed=None):
        super().__init__()
        self._limit = limit
        self._cache = {}

        self._random = Random()
        self.random_choice = self._random.choice
        self.random_int = self._random.randint
        if seed:
            self.seed(seed)

        self._alphabets = {
            "printable": string.printable,
            "letters": string.ascii_letters,
            "uppercase": string.ascii_uppercase,
            "lowercase": string.ascii_lowercase,
            "digits": string.digits,
            "punctuation": string.punctuation,
            "nondigits": string.ascii_letters + string.punctuation,
            "nonletters": string.digits + string.punctuation,
            "whitespace": string.whitespace,
            "nonwhitespace": string.printable.strip(),
            "normal": string.ascii_letters + string.digits + " ",
            "word": string.ascii_letters + string.digits + "_",
            "nonword": "".join(
                set(string.printable).difference(
                    string.ascii_letters + string.digits + "_"
                )
            ),
            "postalsafe": string.ascii_letters + string.digits + " .-#/",
            "urlsafe": string.ascii_letters + string.digits + "-._~",
            "domainsafe": string.ascii_letters + string.digits + "-",
        }

        self._categories = {
            "category_digit": lambda: self._alphabets["digits"],
            "category_not_digit": lambda: self._alphabets["nondigits"],
            "category_space": lambda: self._alphabets["whitespace"],
            "category_not_space": lambda: self._alphabets["nonwhitespace"],
            "category_word": lambda: self._alphabets["word"],
            "category_not_word": lambda: self._alphabets["nonword"],
        }

        self._cases = {
            "literal": lambda x: chr(x),
            "not_literal": lambda x: self.random_choice(
                string.printable.replace(chr(x), "")
            ),
            "at": lambda x: "",
            "in": lambda x: self._handle_in(x),
            "any": lambda x: self.random_choice(string.printable.replace("\n", "")),
            "range": lambda x: [chr(i) for i in range(x[0], x[1] + 1)],
            "category": lambda x: self._categories[str(x).lower()](),
            "branch": lambda x: "".join(
                self._handle_state(i) for i in self.random_choice(x[1])
            ),
            "subpattern": lambda x: self._handle_group(x),
            "assert": lambda x: self._handle_assertion(x, negative=False),
            "assert_not": lambda x: self._handle_assertion(x, negative=True),
            "groupref": lambda x: self._cache[x],
            "min_repeat": lambda x: self._handle_repeat(*x),
            "max_repeat": lambda x: self._handle_repeat(*x),
            "negate": lambda x: [False],
        }

    def xeger(self, string_or_regex):
        try:
            pattern = string_or_regex.pattern
            flags = string_or_regex.flags

        except AttributeError:
            pattern = string_or_regex
            flags = 0


        parsed = sre_parse.parse(pattern, flags)

        result = self._build_string(parsed)
        self._cache.clear()
        return result

    @property
    def random(self):
        return self._random

    @random.setter
    def random(self, random_instance):
        self._random = random_instance
        self.random_choice = self._random.choice
        self.random_int = self._random.randint

    def seed(self, seed):
        self._random.seed(seed)

    def _build_string(self, parsed):
        return "".join(self._handle_state(state) for state in parsed)

    def _handle_state(self, state):
        opcode, value = state
        return self._cases[str(opcode).lower()](value)

    def _handle_assertion(self, value, negative):
        kind = "lookbehind" if value[0] < 0 else "lookahead"
        if negative:
            kind = "negative " + kind
        raise NotImplementedError(f"{kind} assertions are not supported")

    def _handle_group(self, value):
        result = "".join(self._handle_state(i) for i in value[3])
        if value[0]:
            self._cache[value[0]] = result
        return result

    def _handle_in(self, value):
        candidates = list(itertools.chain(*(self._handle_state(i) for i in value)))
        if candidates[0] is False:
            candidates = set(string.printable).difference(candidates[1:])
            return self.random_choice(list(candidates))
        return self.random_choice(candidates)

    def _handle_repeat(self, start_range, end_range, value):
        result = []
        end_range = min((end_range, self._limit))
        times = self.random_int(start_range, max(start_range, end_range))
        for _ in range(times):
            result.append("".join(self._handle_state(i) for i in value))
        return "".join(result)

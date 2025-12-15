import unittest
from unittest.mock import patch, mock_open
import data as test_data

def recursive_type_str(obj: object) -> str:
    def _is_container(obj: object) -> bool:
        """Check if it can contain elements but is not a string
        
        i.e., things like list, set, tuple, dict
        """
        return hasattr(obj, '__iter__') and hasattr(obj, '__contains__') and not isinstance(obj, str)

    def _traverse_type(obj: object) -> str:
        if _is_container(obj):
            obj_name = obj.__class__.__name__
            types = [_traverse_type(item) for item in obj]
            match obj_name:
                case "dict":
                    value_types = [_traverse_type(item) for item in obj.values()]
                    key_hint = "|".join(sorted(list(set(types))))
                    value_hint = "|".join(sorted(list(set(value_types))))
                    hint = f"{obj_name}[{key_hint},{value_hint}]"
                case "tuple":
                    hint = f"{obj_name}[{",".join(types)}]"
                case _:
                    hint = f"{obj_name}[{"|".join(sorted(list(set(types))))}]"
            return hint
        else:
            return obj.__class__.__name__
    
    return _traverse_type(obj)

class TestFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.submitted = True
        try: # import the package
            import magnumopus
            import magnumopus.sam
            from magnumopus.sam import SAM
            cls.sam_class = SAM
            cls.imported = True
        
        except Exception as e:
            cls.imported = False
            cls.error = e
        
        try:
            with patch("builtins.open", mock_open(read_data=test_data.MINIMAL_SAM)):
                _ = SAM.from_sam("fakepath")
                cls.can_instance = True
        except Exception as e:
            cls.can_instance = False
            cls.error = e

    def check_class_method(self, cls, meth):
        """Check class for a method and print a clear message if absent

        Args:
            meth (str): The method of which to assess the existence callable-ity
        """
        # Figure out if message should say a or an for this method
        a_an = "an" if meth[0] in {"a", "e", "i", "o" "u"} else "a"
        if not hasattr(cls, meth):
            self.fail(f"Your {cls.__name__} class does not have {a_an} {meth} method.")
        else:
            if not callable(eval(f"cls.{meth}")):
                self.fail(f"Your {cls.__name__} class does have {a_an} {meth} attribute, but it is not callable")

    def check_method_output(self, instance, method, expected, tested_data, args=(), kwargs=None, comparison=None):
        """Compare an output of a class method to an expected value

        Args:
            instance (Object): The instance you want to assess
            method (str): The method whose return value should be compared
            args (tuple[any]): The arguments to provide to the method when called
            kwargs (dict[str, any]): The keyword arguments to provide to the method when called
            expected (any): The expected value
            tested_data (str): the nature of the tested data
            comparison (callable): a function to compare the results. will be called with (result, expected) and should return bool
        """
        if kwargs == None:
            kwargs = {}
        a_an = "an" if tested_data[0] in {"a", "e", "i", "o", "u"} else "a"
        try:
            value = eval(f"instance.{method}(*args, **kwargs)")
        except Exception as e:
            self.fail(f"Your {instance.__class__.__name__}.{method} for {a_an} {tested_data}, when it was run with input {args}. The error was {e}")
        expected_ret_type = recursive_type_str(expected)
        self.check_method_return_type(instance, method, tested_data, args, kwargs, expected_ret_type)
        try:
            if comparison is not None:
                assert comparison(value, expected)
            else:
                assert value == expected
        except:
            self.fail(f"Your {instance.__class__.__name__}.{method} returned {repr(value)} for {a_an} {tested_data}, when it should have returned {repr(expected)}.")


    def check_method_return_type(self, instance, method, tested_data, args=(), kwargs=None, expected_type=None):
        """Compare an return type of a class method to an expected return type

        Args:
            instance (Object): The instance you want to assess
            method (str): The method whose return value should be compared
            args (tuple[any]): The arguments to provide to the method when called
            kwargs (dict[str, any]): The keyword arguments to provide to the method when called
            tested_data (str): the nature of the tested data
            expected_type (str): The expected return type
        """
        if kwargs == None:
            kwargs = {}
        a_an = "an" if tested_data[0] in {"a", "e", "i", "o", "u"} else "a"
        try:
            value = eval(f"instance.{method}(*args, **kwargs)")
        except Exception as e:
            self.fail(f"Your {instance.__class__.__name__}.{method} for {a_an} {tested_data}, when it was run with input {args}. The error was {e}")
        return_type = recursive_type_str(value) 
        if return_type != expected_type:
            self.fail(f"Your {instance.__class__.__name__}.{method} return type is {return_type}, when it should have been {expected_type}.")

    def basic_fail(self):
        if not self.submitted:
            self.fail("Your submission is lacking a magnumopus.py file or an __init__.py file and can't be processed.")
        if not self.imported:
            self.fail(f"Unable to import magnumopus.sam.SAM: {self.error}")
        if not self.can_instance:
            self.fail(f"Unable to create an instance of your SAM class: {self.error}")

    def test_submitted_files(self):
        """Check submitted files"""
        if not self.submitted:
            self.fail("Your submission is lacking a magnumopus.py file or an __init__.py file and can't be processed.")
        else:
            print(f"magnumopus package submitted successfully")

    def test_magop_import(self):
        """Check magnumopus import"""
        if not self.imported:
            # Something about importing isn't working.
            try:
                import magnumopus
            except Exception as e:
                self.fail(
                    f"Unable to import your magnumopus package due to error:\n{e}"
                )
        print(f"magnumopus package imported successfully")

    def test_sam_import(self):
        """Check magnumopus.sam import"""
        if not self.imported:
            # Something about importing isn't working.
            try:
                import magnumopus.sam
            except Exception as e:
                self.fail(
                    f"Unable to import your magnumopus.sam due to error:\n{e}"
                )
        print(f"magnumopus.sam imported successfully")


    def test_sam_class_import(self):
        """Check SAM import"""
        if not self.imported:
            # Something about importing isn't working.
            try:
                import magnumopus.sam.SAM
            except Exception as e:
                self.fail(
                    f"Unable to import magnumopus.sam.SAM due to error:\n{e}"
                )
        print(f"magnumopus.sam.SAM imported successfully")

    @patch("builtins.open", mock_open(read_data=test_data.MINIMAL_SAM))
    def test_sam_class_can_be_instantiated(self):
        """Can the Read class be instantiated from a SAM entry"""
        try:
            _ = self.sam_class.from_sam("patch_data")
        except Exception as e:
            self.fail(f"Your SAM class from_sam classmethod does not create an instance of the class when given a SAM entry:\n{e}")
        print("yes")


    def test_from_sam_method_exists(self):
        """Does the SAM class have a 'from_sam' classmethod"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "from_sam")
        method = self.sam_class.from_sam
        bound_to = getattr(method, '__self__', None)
        if not isinstance(bound_to, type):
            # must be bound to a class
            self.fail("from_sam is not a classmethod")
        name = method.__name__
        for cls in bound_to.__mro__:
            descriptor = vars(cls).get(name)
            if descriptor is not None:
                if not isinstance(descriptor, classmethod):
                    self.fail("from_sam is not a classmethod")
                print("yes")
                return
        self.fail("from_sam is not a classmethod of SAM or any class in its mro")

    @patch("builtins.open", mock_open(read_data=test_data.MINIMAL_SAM))
    def test_from_sam_method_creates_instance(self):
        """Does the SAM.from_sam method return a SAM instance"""
        self.basic_fail()
        inst = self.sam_class.from_sam("fakepath")
        if not isinstance(inst, self.sam_class):
            self.fail(
                "SAM.from_sam does not return an instance of SAM, but of "
                f"{inst.__class__.__name__}"
            )
        print("yes")

    def test_reads_at_pos_method_exists(self):
        """Does the SAM class have a 'reads_at_pos' method"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "reads_at_pos")
        print("yes")


    def test_pileup_at_pos_method_exists(self):
        """Does the SAM class have a 'pileup_at_pos' method"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "pileup_at_pos")
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.INDELS_SAM))
    def test_pileup_at_pos_method_basic(self):
        """Does the 'pileup_at_pos' method behave as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "pileup_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['G', 'G', 'G', 'G'], ['F', 'F', 'F', 'F']),
            args=("Bacillus_subtilis", 402),
            tested_data="a position corresponding to normally mapped bases"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SECONDARY_CONSENSUS_SAM))
    def test_pileup_at_pos_method_secondary(self):
        """Does the 'pileup_at_pos' method handle secondary mappings as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "pileup_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['C'], ['F']),
            args=("Bacillus_subtilis", 5),
            tested_data="a position with bases from secondary mapping reads"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SUPPLEMENTAL_CONSENSUS_SAM))
    def test_pileup_at_pos_method_supplemental(self):
        """Does the 'pileup_at_pos' method handle supplemental mappings as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "pileup_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['C'], ['F']),
            args=("Bacillus_subtilis", 5),
            tested_data="a position with bases from supplemental mapping reads"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.INDELS_SAM))
    def test_pileup_at_pos_method_handles_deletions(self):
        """Does the 'pileup_at_pos' method handle deletions as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "pileup_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['T', 'T', 'T', 'T'], ['F', 'F', 'F', 'F']),
            args=("Bacillus_subtilis", 476),
            tested_data="a position corresponding to normally mapped bases"
        )
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['', '', '', ''], ['', '', '', '']),
            args=("Bacillus_subtilis", 477),
            tested_data="a position corresponding to a deleted base"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.INDELS_SAM))
    def test_pileup_at_pos_method_handles_insertions(self):
        """Does the 'pileup_at_pos' method handle insertions as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "pileup_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        # base before insertion
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['A', 'A', 'A', 'A'], [':', 'F', 'F', 'F']),
            args=("Bacillus_subtilis", 460),
            tested_data="a position corresponding to normally mapped bases",
            comparison=lambda x, y: set(x[0]) == set(y[0]) and  set(x[1]) == set(y[1])
        )
        # insertion base
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['CATATGTGT', 'CATATGTGT', 'CATATGTGT', 'CATATGTGT'], ['FF:FFFFFF', 'FFFF:FFFF', 'FFFFFFFFF', 'FFFFFFFFF']),
            args=("Bacillus_subtilis", 461),
            tested_data="a position corresponding to inserted bases",
            comparison=lambda x, y: set(x[0]) == set(y[0]) and  set(x[1]) == set(y[1])
        )
        # base after insertion
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['A', 'A', 'A', 'A'], ['F', ':', 'F', 'F']),
            args=("Bacillus_subtilis", 462),
            tested_data="a position corresponding to normally mapped bases",
            comparison=lambda x, y: set(x[0]) == set(y[0]) and  set(x[1]) == set(y[1])
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SOFT_SAM))
    def test_pileup_at_pos_method_handles_soft_clipping(self):
        """Does the 'pileup_at_pos' method handle soft clipping as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "pileup_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        # base after clipping
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['G', 'G', 'G', 'G'], ['F', 'F', 'F', ':']),
            args=("Bacillus_subtilis", 8),
            tested_data="a position corresponding to normally mapped bases",
            comparison=lambda x, y: set(x[0]) == set(y[0]) and  set(x[1]) == set(y[1])
        )
        # position before first mapped base - within soft clipping range
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=([], []),
            args=("Bacillus_subtilis", 7),
            tested_data="a position corresponding to an unmapped base where reads are soft clipped on the left"
        )
        # base before right clip
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['G', 'G', 'G', 'G'], ['F', 'F', ':', 'F']),
            args=("Bacillus_subtilis", 70),
            tested_data="a position corresponding to normally mapped bases before soft clipping on the right",
            comparison=lambda x, y: set(x[0]) == set(y[0]) and  set(x[1]) == set(y[1])
        )
        # right clipped position
        self.check_method_output(
            instance=inst,
            method="pileup_at_pos",
            expected=(['A', 'A'], ['F', 'F']),
            args=("Bacillus_subtilis", 71),
            tested_data="a position corresponding to right clipped bases in subset of reads",
        )
        print("yes")

    def test_consensus_at_pos_method_exists(self):
        """Does the SAM class have a 'consensus_at_pos' method"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.INDELS_SAM))
    def test_consensus_at_pos_method_basic(self):
        """Does the 'consensus_at_pos' method behave as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="G",
            args=("Bacillus_subtilis", 402),
            tested_data="a position corresponding to normally mapped bases"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SECONDARY_CONSENSUS_SAM))
    def test_consensus_at_pos_method_secondary(self):
        """Does the 'consensus_at_pos' method handle secondary mappings as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="C",
            args=("Bacillus_subtilis", 5),
            tested_data="a position with bases from secondary mapping reads"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SUPPLEMENTAL_CONSENSUS_SAM))
    def test_consensus_at_pos_method_supplemental(self):
        """Does the 'consensus_at_pos' method handle supplemental mappings as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="C",
            args=("Bacillus_subtilis", 5),
            tested_data="a position with bases from supplemental mapping reads"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.INDELS_SAM))
    def test_consensus_at_pos_method_handles_deletions(self):
        """Does the 'consensus_at_pos' method handle deletions as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="T",
            args=("Bacillus_subtilis", 476),
            tested_data="a position corresponding to normally mapped bases"
        )
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="",
            args=("Bacillus_subtilis", 477),
            tested_data="a position corresponding to a deleted base"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.INDELS_SAM))
    def test_consensus_at_pos_method_handles_insertions(self):
        """Does the 'consensus_at_pos' method handle insertions as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        # base before insertion
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="A",
            args=("Bacillus_subtilis", 460),
            tested_data="a position corresponding to normally mapped bases"
            )
        # insertion base
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="CATATGTGT",
            args=("Bacillus_subtilis", 461),
            tested_data="a position corresponding to inserted bases"
        )
        # base after insertion
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="A",
            args=("Bacillus_subtilis", 462),
            tested_data="a position corresponding to normally mapped bases"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SOFT_SAM))
    def test_consensus_at_pos_method_handles_soft_clipping(self):
        """Does the 'consensus_at_pos' method handle soft clipping as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        # base before insertion
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="G",
            args=("Bacillus_subtilis", 8),
            tested_data="a position corresponding to normally mapped bases"
            )
        # soft clipped left base
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="",
            args=("Bacillus_subtilis", 7),
            tested_data="a position corresponding to an unmapped base where reads are soft clipped on the left"
        )
        # base before right clip
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="G",
            args=("Bacillus_subtilis", 70),
            tested_data="a position corresponding to normally mapped bases before soft clipping on the right"
        )
        # right clipped position
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="A",
            args=("Bacillus_subtilis", 71),
            tested_data="a position corresponding to right clipped bases in subset of reads"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.MINORITY_CONFLICTING_BASES_SAM))
    def test_consensus_at_pos_method_handles_minor_disagree(self):
        """Does the 'consensus_at_pos' method handle a minority of reads disagreeing with the majority base call as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        # base before insertion
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="C",
            args=("Bacillus_subtilis", 4),
            tested_data="a position where a minority of reads disagree with the majority base call"
            )
        print("yes")


    @patch("builtins.open", mock_open(read_data=test_data.MAJORITY_CONFLICTING_BASES_SAM))
    def test_consensus_at_pos_method_handles_major_disagree(self):
        """Does the 'consensus_at_pos' method handle a majority of reads disagreeing about the base call as expected"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus_at_pos")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus_at_pos",
            expected="N",
            args=("Bacillus_subtilis", 8),
            tested_data="a position where a majority of reads disagree with the majority base call"
            )
        print("yes")


    def test_consensus_method_exists(self):
        """Does the SAM class have a 'consensus' method"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus")
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SIMPLE_CONSENSUS_SAM))
    def test_consensus_method_basic(self):
        """Does the 'consensus' method behave as expected for a simple input"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus",
            expected="CAGCCGCGGTAATCCGGAGGTGGCAAGCGTTATCCGGAATTATTGGGCGTAAAGCGCGCGTAGGCGGTTTTTTAAGTCTGATGTGAAAGCCCACGGCTCAACCGTGGAGGGTCATTGGAAACTGGAAAACTTGAGTGCAGAAGAGGAAAG",
            args=("Bacillus_subtilis",),
            tested_data="a sequence to which reads mapped with no indels or clipping"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SIMPLE_CONSENSUS_SAM))
    def test_consensus_method_fake_seq(self):
        """Does the 'consensus' method behave as expected for a sequence that doesn't exist"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus",
            expected="",
            args=("Not_a_real_seq",),
            tested_data="a sequence to which no reads were mapped"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.SOFT_CLIP_CONSENSUS_SAM))
    def test_consensus_method_soft_clip(self):
        """Does the 'consensus' method behave as expected with soft clipping"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus",
            expected="CAGCCGCGGTAATCCGGAGGTGGCAAGCGTTATCCGGAATTATTGGGCGTAAAGCGCGCGTAGGCGGTTTTTTAAGTCTGATGTGAAAGCCCACGGCTCAACCGTGGAGGGTCATTGGAAACTGGAAAACTTGAGTGCAGAAGAGGAAAG",
            args=("Bacillus_subtilis",),
            tested_data="a sequence to which reads mapped with soft clipping"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.DELETION_CONSENSUS_SAM))
    def test_consensus_method_deletion(self):
        """Does the 'consensus' method behave as expected with a deletion in the reads"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus",
            expected="CAGCCGCGGTAATCCGGAGGTGGCAAGCGTTATCCTATTGGGCGTAAAGCGCGCGTAGGCGGTTTTTTAAGTCTGATGTGAAAGCCCACGGCTCAACCGTGGAGGGTCATTGGAAACTGGAAAACTTGAGTGCAGAAGAGGAAAG",
            args=("Bacillus_subtilis",),
            tested_data="a sequence to which reads mapped with a deletion"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.INSERTION_CONSENSUS_SAM))
    def test_consensus_method_insertion(self):
        """Does the 'consensus' method behave as expected with an insertion in the reads"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus",
            expected="CAGCCGCGGTAATCCGGAGGTGGCAAGCGTTATCCGGAATAAAAATATTGGGCGTAAAGCGCGCGTAGGCGGTTTTTTAAGTCTGATGTGAAAGCCCACGGCTCAACCGTGGAGGGTCATTGGAAACTGGAAAACTTGAGTGCAGAAGAGGAAAG",
            args=("Bacillus_subtilis",),
            tested_data="a sequence to which reads mapped with an insertion"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.MINORITY_CONFLICTING_BASES_SAM))
    def test_consensus_method_minor_disagree(self):
        """Does the 'consensus' method behave as expected when a minority of reads disagree about base calls"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus",
            expected="CAGCCGCGGTAATCCGGAGG",
            args=("Bacillus_subtilis",),
            tested_data="a sequence to which reads mapped with a minority of reads disagreeing about base calls"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.MAJORITY_CONFLICTING_BASES_SAM))
    def test_consensus_method_major_disagree(self):
        """Does the 'consensus' method behave as expected when a majority of reads disagree about base calls"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="consensus",
            expected="CAGCCGCNNNNNTCCGGAGG",
            args=("Bacillus_subtilis",),
            tested_data="a sequence to which reads mapped with a majority of reads disagreeing about base calls"
        )
        print("yes")

    def test_best_consensus_method_exists(self):
        """Does the SAM class have a 'best_consensus' method"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "best_consensus")
        print("yes")


    @patch("builtins.open", mock_open(read_data=test_data.SIMPLE_CONSENSUS_SAM))
    def test_best_consensus_method_basic(self):
        """Does the 'best_consensus' method behave as expected for a simple input"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "best_consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="best_consensus",
            expected="CAGCCGCGGTAATCCGGAGGTGGCAAGCGTTATCCGGAATTATTGGGCGTAAAGCGCGCGTAGGCGGTTTTTTAAGTCTGATGTGAAAGCCCACGGCTCAACCGTGGAGGGTCATTGGAAACTGGAAAACTTGAGTGCAGAAGAGGAAAG",
            tested_data="a SAM file with reads all mapped to a single reference"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.MAJORITY_READS_ONE_REF_SAM))
    def test_best_consensus_method_two_ref(self):
        """Does the 'best_consensus' method behave as expected for an input with reads mapped to two references"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "best_consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="best_consensus",
            expected="CAGCCGCGGTAATCCGGAGGTGGCAAGCGTTATCCGGAATTATTGGGCGTAAAGCGCGCGTAGGCGGTTTTTTAAGTCTGATGTGAAAGCCCACGGCTCAACCGTGGAGGGTCATTGGAAACTGGAAAACTTGAGTGCAGAAGAGGAAAG",
            tested_data="a SAM file with a minority of reads mapped to a second, longer reference"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.MIN_READS_BUT_MAJ_BASES_ONE_REF_SAM))
    def test_best_consensus_method_minority_reads_majority_bases(self):
        """Does the 'best_consensus' method behave as expected when the minority of reads, but majority of bases map to a reference"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "best_consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="best_consensus",
            expected="ATCAAACATCATAATTTTTATGGAGAGTTTGATCCTGGCTCAGGATGAACGCTGGCGGCGTGCCTAATACATGCAAGTCGAGCGAACGGACGAGAAGCTT",
            tested_data="a SAM file with a minority of reads mapped to a second, longer reference"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.MAJORITY_SECONDARY_SAM))
    def test_best_consensus_method_majority_secondary(self):
        """Does the 'best_consensus' method behave as expected when majority of reads and mapped bases are part of secondary mappings"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "best_consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="best_consensus",
            expected="CAGCCGCGGTAATCCGGAGGTGGCAAGCGTTATCCGGAATTATTGGGCGTAAAGCGCGCGTAGGCGGTTTTTTAA",
            tested_data="a SAM file where the majority of mapped reads and bases are part of secondary mappings"
        )
        print("yes")

    @patch("builtins.open", mock_open(read_data=test_data.MAJORITY_SUPPLEMENTAL_SAM))
    def test_best_consensus_method_majority_supplemental(self):
        """Does the 'best_consensus' method behave as expected when majority of reads and mapped bases are part of supplemental mappings"""
        self.basic_fail()
        self.check_class_method(self.sam_class, "best_consensus")
        inst = self.sam_class.from_sam("fakepath")
        self.check_method_output(
            instance=inst,
            method="best_consensus",
            expected="CAGCCGCGGTAATCCGGAGGTGGCAAGCGTTATCCGGAATTATTGGGCGTAAAGCGCGCGTAGGCGGTTTTTTAA",
            tested_data="a SAM file where the majority of mapped reads and bases are part of supplemental mappings"
        )
        print("yes")
